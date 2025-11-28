"""A module containing SSO endpoints for Microsfot."""

from datetime import UTC, datetime, timedelta
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Security, status
from fastapi.responses import RedirectResponse
from fastapi.security import APIKeyCookie
from fastapi_sso.sso.microsoft import MicrosoftSSO
from jose import jwt
from settings import MS_SETTINGS
from starlette.requests import Request

from user_sso.models import User

if not MS_SETTINGS.MS_CLIENT_ID or not MS_SETTINGS.MS_CLIENT_SECRET or not MS_SETTINGS.MS_TENANT:
    error_message = "Missing required environment variables for Microsoft SSO"
    raise ValueError(error_message)

microsoft_sso = MicrosoftSSO(MS_SETTINGS.MS_CLIENT_ID, MS_SETTINGS.MS_CLIENT_SECRET, tenant=MS_SETTINGS.MS_TENANT)

AUTH_ROUTER = APIRouter()


async def get_logged_user(cookie: str = Security(APIKeyCookie(name="token"))) -> User:
    """Get user's JWT stored in cookie 'token', parse it and return the user's OpenID."""
    try:
        claims = jwt.decode(cookie, key=MS_SETTINGS.MS_SECRET_KEY, algorithms=["HS256"])
        return User(**claims["pld"])
    except Exception as error:
        raise HTTPException(status_code=401, detail="Invalid authentication credentials") from error


@AUTH_ROUTER.get("/me", tags=["Microsoft SSO"])
async def me(current_user: Annotated[User, Depends(get_logged_user)]) -> User:
    """Returns the current user."""
    return current_user


@AUTH_ROUTER.get("/login", tags=["Microsoft SSO"])
async def microsoft_login(request: Request) -> RedirectResponse:
    """Handles the Microsoft SSO callback and manages user data.

    This endpoint processes the response from Microsoft after the user
    completes the login process.An access token is created and stored in a cookie.

    """
    redirect_url = str(request.url_for("callback_redirect"))

    async with microsoft_sso:
        return await microsoft_sso.get_login_redirect(params={"prompt": "login"}, redirect_uri=redirect_url)


@AUTH_ROUTER.get("/callback", tags=["Microsoft SSO"], name="callback_redirect")
async def microsoft_callback(request: Request) -> RedirectResponse:
    """Process login response from Microsoft and return user info."""
    async with microsoft_sso:
        openid = await microsoft_sso.verify_and_process(request)
    if not openid:
        raise HTTPException(status_code=401, detail="Authentication failed")

    expiration = datetime.now(tz=UTC) + timedelta(hours=3)

    token = jwt.encode(
        {"pld": openid.dict(), "exp": expiration, "sub": openid.id}, key=MS_SETTINGS.MS_SECRET_KEY, algorithm="HS256"
    )
    response = RedirectResponse(url="/")
    response.set_cookie(key="token", value=token, expires=expiration, secure=True, httponly=True)
    return response


@AUTH_ROUTER.get("/logout", summary="Logout a user", tags=["Microsoft SSO"])
async def logout() -> RedirectResponse:
    """Logout a user, remove the token from cookies, and redirect to '/'."""
    try:
        response = RedirectResponse(url="/", status_code=status.HTTP_302_FOUND)
        response.set_cookie(
            key="token", value="", expires=0, max_age=0, path="/", httponly=True, secure=True, samesite="lax"
        )

        return response

    except Exception as e:
        raise HTTPException(
            status_code=500, detail=f"An unexpected error occurred. Report this message to support: {e}"
        ) from e
