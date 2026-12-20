from functools import lru_cache
from typing import Annotated, Any
from uuid import UUID

import jwt
from fastapi import Depends
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from jwt import PyJWKClient

from app.core.config import Settings, get_settings
from app.core.errors import AppError

bearer_scheme = HTTPBearer(auto_error=False)


@lru_cache
def get_jwks_client(jwks_url: str) -> PyJWKClient:
    return PyJWKClient(jwks_url, cache_keys=True)


def _unauthenticated() -> AppError:
    return AppError(401, "UNAUTHENTICATED", "Authentication is required")


def resolve_jwks_url(settings: Settings) -> str:
    if settings.supabase_jwks_url:
        return settings.supabase_jwks_url
    if settings.supabase_url:
        return settings.supabase_url.rstrip("/") + "/auth/v1/.well-known/jwks.json"
    raise _unauthenticated()


def verify_access_token(token: str, settings: Settings | None = None) -> dict[str, Any]:
    active_settings = settings or get_settings()
    jwks_url = resolve_jwks_url(active_settings)
    issuer = None
    if active_settings.supabase_url:
        issuer = active_settings.supabase_url.rstrip("/") + "/auth/v1"

    try:
        signing_key = get_jwks_client(jwks_url).get_signing_key_from_jwt(token)
        payload = jwt.decode(
            token,
            signing_key.key,
            algorithms=["ES256", "RS256"],
            audience="authenticated",
            issuer=issuer,
            options={"require": ["exp", "sub", "aud"]},
        )
    except AppError:
        raise
    except Exception as exc:
        raise _unauthenticated() from exc

    subject = payload.get("sub")
    try:
        UUID(str(subject))
    except (TypeError, ValueError) as exc:
        raise _unauthenticated() from exc
    return payload


def get_current_user_id(
    credentials: Annotated[HTTPAuthorizationCredentials | None, Depends(bearer_scheme)],
) -> UUID:
    if credentials is None or credentials.scheme.lower() != "bearer":
        raise _unauthenticated()
    payload = verify_access_token(credentials.credentials)
    return UUID(str(payload["sub"]))
