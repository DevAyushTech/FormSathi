from dataclasses import dataclass
from typing import Annotated

from fastapi import Depends, HTTPException
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from app.config import settings
from app.core.supabase import get_supabase_client


bearer_scheme = HTTPBearer(auto_error=False)


@dataclass(frozen=True)
class AuthenticatedUser:
    user_id: str
    access_token: str


def get_authenticated_user(
    credentials: Annotated[
        HTTPAuthorizationCredentials | None, Depends(bearer_scheme)
    ],
) -> AuthenticatedUser:
    if settings.environment == "test":
        return AuthenticatedUser(user_id="test-user", access_token="test-token")
    if credentials is None:
        raise HTTPException(
            status_code=401,
            detail="Authentication required.",
            headers={"WWW-Authenticate": "Bearer"},
        )
    token = credentials.credentials
    try:
        response = get_supabase_client().auth.get_user(token)
        user = response.user
        if user is None:
            raise HTTPException(
                status_code=401, detail="Invalid authentication token."
            )
        return AuthenticatedUser(user_id=str(user.id), access_token=token)
    except HTTPException:
        raise
    except Exception:
        raise HTTPException(
            status_code=401,
            detail="Invalid or expired authentication token.",
            headers={"WWW-Authenticate": "Bearer"},
        ) from None


CurrentUser = Annotated[AuthenticatedUser, Depends(get_authenticated_user)]


def get_optional_user(
    credentials: Annotated[
        HTTPAuthorizationCredentials | None, Depends(bearer_scheme)
    ],
) -> AuthenticatedUser | None:
    if credentials is None:
        return None
    return get_authenticated_user(credentials)


OptionalUser = Annotated[AuthenticatedUser | None, Depends(get_optional_user)]
