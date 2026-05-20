import time
import uuid

from fastapi import HTTPException, status
from jwt import DecodeError, ExpiredSignatureError, InvalidTokenError, encode, decode

from lib.auth.config import get_auth_settings

settings = get_auth_settings()


def _now_timestamp() -> int:
    return int(time.time())


def _expires_at(seconds: int) -> int:
    return _now_timestamp() + seconds


def create_access_token(subject: str) -> tuple[str, int]:
    expiry = _expires_at(settings.access_token_expire_minutes * 60)
    payload = {
        "sub": str(subject),
        "type": "access",
        "iat": _now_timestamp(),
        "exp": expiry,
    }
    token = encode(payload, settings.jwt_private_key, algorithm=settings.jwt_algorithm)
    return token, expiry


def create_refresh_token(subject: str) -> tuple[str, int, str]:
    jti = str(uuid.uuid4())
    expiry = _expires_at(settings.refresh_token_expire_days * 24 * 60 * 60)
    payload = {
        "sub": str(subject),
        "type": "refresh",
        "jti": jti,
        "iat": _now_timestamp(),
        "exp": expiry,
    }
    token = encode(payload, settings.jwt_private_key, algorithm=settings.jwt_algorithm)
    return token, expiry, jti


def decode_token(token: str) -> dict:
    try:
        return decode(
            token,
            settings.jwt_public_key,
            algorithms=[settings.jwt_algorithm],
            options={"require": ["exp", "sub", "type"]},
        )
    except ExpiredSignatureError as exc:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Token has expired.") from exc
    except (InvalidTokenError, DecodeError) as exc:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid token.") from exc
