import hashlib
import secrets
from datetime import datetime, timedelta, timezone

from fastapi import HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import get_settings
from app.core.security import (
    create_access_token,
    create_refresh_token,
    decode_token,
    hash_password,
    verify_password,
)
from app.models.password_reset_token import PasswordResetToken
from app.models.refresh_token import RefreshToken
from app.models.user import User
from app.repositories.password_reset_repository import PasswordResetRepository
from app.repositories.refresh_token_repository import RefreshTokenRepository
from app.repositories.user_repository import UserRepository
from app.schemas.auth import LoginRequest, ResetPasswordRequest, TokenPairResponse
from app.schemas.user import UserCreate, UserResponse


settings = get_settings()


def _sha256(value: str) -> str:
    return hashlib.sha256(value.encode("utf-8")).hexdigest()


class AuthService:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session
        self.users = UserRepository(session)
        self.refresh_tokens = RefreshTokenRepository(session)
        self.password_resets = PasswordResetRepository(session)

    async def register(self, payload: UserCreate) -> TokenPairResponse:
        existing = await self.users.get_by_email(payload.email)
        if existing:
            raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Email is already registered.")

        user = User(
            full_name=payload.full_name,
            email=payload.email.lower(),
            password_hash=hash_password(payload.password),
            role=payload.role,
            preferred_language=payload.preferred_language,
        )
        await self.users.create(user)
        tokens = await self._issue_token_pair(user)
        await self.session.commit()
        return tokens

    async def login(self, payload: LoginRequest) -> TokenPairResponse:
        user = await self.users.get_by_email(payload.email)
        if not user or not verify_password(payload.password, user.password_hash):
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid email or password.")
        if not user.is_active:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="User account is disabled.")
        tokens = await self._issue_token_pair(user)
        await self.session.commit()
        return tokens

    async def refresh(self, refresh_token: str) -> TokenPairResponse:
        claims = self._validate_refresh_token(refresh_token)
        stored_token = await self.refresh_tokens.get_active_by_jti(claims["jti"])
        if not stored_token or stored_token.token_hash != _sha256(refresh_token):
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Refresh token is invalid.")

        user = await self.users.get_by_id(stored_token.user_id)
        if not user or not user.is_active:
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="User is not available.")

        await self.refresh_tokens.revoke(stored_token)
        tokens = await self._issue_token_pair(user)
        await self.session.commit()
        return tokens

    async def logout(self, refresh_token: str) -> None:
        claims = self._validate_refresh_token(refresh_token)
        stored_token = await self.refresh_tokens.get_active_by_jti(claims["jti"])
        if stored_token:
            await self.refresh_tokens.revoke(stored_token)
            await self.session.commit()

    async def issue_password_reset(self, email: str) -> None:
        user = await self.users.get_by_email(email)
        if not user:
            return

        raw_token = secrets.token_urlsafe(48)
        entity = PasswordResetToken(
            user_id=user.id,
            token_hash=_sha256(raw_token),
            expires_at=datetime.now(timezone.utc) + timedelta(minutes=30),
        )
        await self.password_resets.create(entity)
        await self.session.commit()
        print(f"Password reset token for {email}: {raw_token}")

    async def reset_password(self, payload: ResetPasswordRequest) -> None:
        token_hash = _sha256(payload.token)
        reset_token = await self.password_resets.get_active_by_hash(token_hash)
        if not reset_token:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Reset token is invalid or expired.")

        user = await self.users.get_by_id(reset_token.user_id)
        if not user:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found.")

        user.password_hash = hash_password(payload.new_password)
        await self.password_resets.delete(reset_token)
        await self.session.commit()

    async def _issue_token_pair(self, user: User) -> TokenPairResponse:
        access_token, _, _ = create_access_token(user.id)
        refresh_token, refresh_expires_at, refresh_jti = create_refresh_token(user.id)

        entity = RefreshToken(
            user_id=user.id,
            token_hash=_sha256(refresh_token),
            jti=refresh_jti,
            expires_at=refresh_expires_at,
        )
        await self.refresh_tokens.create(entity)

        return TokenPairResponse(
            access_token=access_token,
            refresh_token=refresh_token,
            expires_in=settings.access_token_expire_minutes * 60,
            user=UserResponse.model_validate(user),
        )

    def _validate_refresh_token(self, refresh_token: str) -> dict:
        try:
            claims = decode_token(refresh_token)
        except ValueError as exc:
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail=str(exc)) from exc
        if claims.get("type") != "refresh":
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Token type is invalid.")
        return claims
