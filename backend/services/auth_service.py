from fastapi import HTTPException, status
from passlib.context import CryptContext
from sqlalchemy.ext.asyncio import AsyncSession

from lib.auth.config import get_auth_settings
from lib.auth.jwt import create_access_token, create_refresh_token, decode_token
from repositories.user_repository import UserRepository
from models.user import Role, User

settings = get_auth_settings()
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


class AuthService:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session
        self.users = UserRepository(session)

    async def register(self, payload: dict) -> dict:
        email = payload["email"].lower()
        if await self.users.get_by_email(email):
            raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Email is already registered.")

        user = User(
            full_name=payload["full_name"],
            email=email,
            password_hash=self._hash_password(payload["password"]),
            role=payload.get("role", Role.FARMER),
        )
        await self.users.create(user)
        await self.session.commit()
        return self._build_token_pair(user)

    async def login(self, email: str, password: str) -> dict:
        user = await self.users.get_by_email(email.lower())
        if not user or not self._verify_password(password, user.password_hash):
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid email or password.")
        if not user.is_active:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="User account is disabled.")

        return self._build_token_pair(user)

    async def refresh(self, refresh_token: str) -> dict:
        claims = decode_token(refresh_token)
        if claims.get("type") != "refresh":
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Token type is invalid.")

        user = await self.users.get(claims["sub"])
        if not user or not user.is_active:
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="User is not available.")

        return self._build_token_pair(user)

    async def logout(self, refresh_token: str | None) -> None:
        if refresh_token:
            claims = decode_token(refresh_token)
            if claims.get("type") != "refresh":
                raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Token type is invalid.")

    def _hash_password(self, password: str) -> str:
        return pwd_context.hash(password)

    def _verify_password(self, plain_password: str, password_hash: str) -> bool:
        return pwd_context.verify(plain_password, password_hash)

    def _build_token_pair(self, user: User) -> dict:
        access_token, access_exp = create_access_token(str(user.id))
        refresh_token, refresh_exp, _ = create_refresh_token(str(user.id))
        return {
            "access_token": access_token,
            "refresh_token": refresh_token,
            "expires_in": settings.access_token_expire_minutes * 60,
            "user": {
                "id": str(user.id),
                "full_name": user.full_name,
                "email": user.email,
                "role": user.role.value,
            },
        }
