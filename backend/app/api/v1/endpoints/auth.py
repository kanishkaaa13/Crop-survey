from fastapi import APIRouter, Depends, Response, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_user
from app.core.database import get_db_session
from app.schemas.auth import (
    ForgotPasswordRequest,
    LoginRequest,
    RefreshTokenRequest,
    ResetPasswordRequest,
    TokenPairResponse,
)
from app.schemas.user import UserCreate, UserResponse
from app.services.auth_service import AuthService
router = APIRouter()


@router.post("/signup", response_model=TokenPairResponse, status_code=status.HTTP_201_CREATED)
async def signup(payload: UserCreate, session: AsyncSession = Depends(get_db_session)) -> TokenPairResponse:
    service = AuthService(session)
    return await service.register(payload)


@router.post("/login", response_model=TokenPairResponse)
async def login(payload: LoginRequest, session: AsyncSession = Depends(get_db_session)) -> TokenPairResponse:
    service = AuthService(session)
    return await service.login(payload)


@router.post("/refresh", response_model=TokenPairResponse)
async def refresh_tokens(
    payload: RefreshTokenRequest,
    session: AsyncSession = Depends(get_db_session),
) -> TokenPairResponse:
    service = AuthService(session)
    return await service.refresh(payload.refresh_token)


@router.post("/logout", status_code=status.HTTP_204_NO_CONTENT)
async def logout(
    payload: RefreshTokenRequest,
    response: Response,
    session: AsyncSession = Depends(get_db_session),
) -> Response:
    service = AuthService(session)
    await service.logout(payload.refresh_token)
    return response


@router.get("/me", response_model=UserResponse)
async def me(current_user: UserResponse = Depends(get_current_user)) -> UserResponse:
    return current_user


@router.post("/forgot-password", status_code=status.HTTP_202_ACCEPTED)
async def forgot_password(
    payload: ForgotPasswordRequest,
    session: AsyncSession = Depends(get_db_session),
) -> dict[str, str]:
    service = AuthService(session)
    await service.issue_password_reset(payload.email)
    return {"message": "If the account exists, a password reset token has been issued."}


@router.post("/reset-password", status_code=status.HTTP_200_OK)
async def reset_password(
    payload: ResetPasswordRequest,
    session: AsyncSession = Depends(get_db_session),
) -> dict[str, str]:
    service = AuthService(session)
    await service.reset_password(payload)
    return {"message": "Password updated successfully."}
