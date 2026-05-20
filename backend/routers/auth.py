from typing import Any

from fastapi import APIRouter, Cookie, Depends, HTTPException, Response, status
from pydantic import BaseModel, EmailStr
from sqlalchemy.ext.asyncio import AsyncSession

from core.config import get_settings
from db.session import get_session
from services.auth_service import AuthService
from models.user import Role

settings = get_settings()
router = APIRouter()


class RegisterRequest(BaseModel):
    full_name: str
    email: EmailStr
    password: str
    role: Role = Role.FARMER


class LoginRequest(BaseModel):
    email: EmailStr
    password: str


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    expires_in: int
    user: dict[str, Any]


@router.post("/register", response_model=TokenResponse, status_code=status.HTTP_201_CREATED)
async def register(
    payload: RegisterRequest,
    response: Response,
    session: AsyncSession = Depends(get_session),
) -> TokenResponse:
    service = AuthService(session)
    token_set = await service.register(payload.model_dump())
    response.set_cookie(
        settings.refresh_token_cookie_name,
        token_set["refresh_token"],
        httponly=True,
        secure=settings.refresh_token_cookie_secure,
        samesite=settings.refresh_token_cookie_samesite,
        max_age=settings.refresh_token_expire_seconds,
        path="/",
    )
    return TokenResponse(
        access_token=token_set["access_token"],
        expires_in=token_set["expires_in"],
        user=token_set["user"],
    )


@router.post("/login", response_model=TokenResponse)
async def login(
    payload: LoginRequest,
    response: Response,
    session: AsyncSession = Depends(get_session),
) -> TokenResponse:
    service = AuthService(session)
    token_set = await service.login(payload.email, payload.password)
    response.set_cookie(
        settings.refresh_token_cookie_name,
        token_set["refresh_token"],
        httponly=True,
        secure=settings.refresh_token_cookie_secure,
        samesite=settings.refresh_token_cookie_samesite,
        max_age=settings.refresh_token_expire_seconds,
        path="/",
    )
    return TokenResponse(
        access_token=token_set["access_token"],
        expires_in=token_set["expires_in"],
        user=token_set["user"],
    )


@router.post("/refresh", response_model=TokenResponse)
async def refresh(
    response: Response,
    refresh_token: str | None = Cookie(None, alias=settings.refresh_token_cookie_name),
    session: AsyncSession = Depends(get_session),
) -> TokenResponse:
    if not refresh_token:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Refresh token is required.")
    service = AuthService(session)
    token_set = await service.refresh(refresh_token)
    response.set_cookie(
        settings.refresh_token_cookie_name,
        token_set["refresh_token"],
        httponly=True,
        secure=settings.refresh_token_cookie_secure,
        samesite=settings.refresh_token_cookie_samesite,
        max_age=settings.refresh_token_expire_seconds,
        path="/",
    )
    return TokenResponse(
        access_token=token_set["access_token"],
        expires_in=token_set["expires_in"],
        user=token_set["user"],
    )


@router.post("/logout", status_code=status.HTTP_204_NO_CONTENT)
async def logout(
    response: Response,
    refresh_token: str | None = Cookie(None, alias=settings.refresh_token_cookie_name),
    session: AsyncSession = Depends(get_session),
) -> Response:
    service = AuthService(session)
    await service.logout(refresh_token)
    response.delete_cookie(settings.refresh_token_cookie_name, path="/")
    return response
