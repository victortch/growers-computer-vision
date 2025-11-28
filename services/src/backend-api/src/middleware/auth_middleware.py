"Auth middleware class."

import json
from collections.abc import Awaitable, Callable
from typing import Any

from fastapi import HTTPException, Request
from httpx import RequestError
from jose import jwt
from jose.exceptions import ExpiredSignatureError, JWTClaimsError, JWTError
from pydantic import BaseModel
from settings import MS_SETTINGS
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.responses import Response

EXCLUDED_ROUTES = ["/api/microsoft/login", "/api/microsoft/callback", "/api/dashboard"]


class TokenPayload(BaseModel):
    """TokenPayload model."""

    sub: str
    name: str
    email: str
    roles: list[str] | None = []


class AuthMiddleware(BaseHTTPMiddleware):
    "Authentication middleware for validating token."

    async def validate_token(self, token: str) -> dict[str, Any]:
        """Validate JWT token, including expiration check."""
        try:
            decoded_token = jwt.decode(
                token,
                MS_SETTINGS.MS_SECRET_KEY,
                algorithms=["HS256"],
            )
            return dict(decoded_token)

        except ExpiredSignatureError as err:
            raise HTTPException(status_code=401, detail="Token expired") from err
        except JWTClaimsError as err:
            raise HTTPException(status_code=401, detail="Invalid token claims") from err
        except JWTError as err:
            raise HTTPException(status_code=401, detail="Invalid authentication token") from err

    async def dispatch(self, request: Request, call_next: Callable[[Request], Awaitable[Response]]) -> Response:
        """Middleware to check authentication for every request, except excluded routes."""
        path = request.url.path

        if any(path.startswith(route) for route in EXCLUDED_ROUTES):
            return await call_next(request)

        auth_header = request.headers.get("Authorization")
        token = None

        if auth_header and auth_header.startswith("Bearer "):
            token = auth_header.split(" ")[1]

        if not token:
            token = request.cookies.get("token")
            if not token:
                return Response(
                    content=json.dumps({"detail": "Unauthorized"}), status_code=401, media_type="application/json"
                )

        try:
            request.state.user = await self.validate_token(token)
        except HTTPException as e:
            return Response(
                content=json.dumps({"detail": str(e.detail)}), status_code=e.status_code, media_type="application/json"
            )
        except RequestError as req_err:
            return Response(
                content=json.dumps({"detail": "Authentication service unreachable", "error": str(req_err)}),
                status_code=503,
                media_type="application/json",
            )
        except JWTError as jwt_err:
            return Response(
                content=json.dumps({"detail": "Invalid authentication token", "error": str(jwt_err)}),
                status_code=401,
                media_type="application/json",
            )

        return await call_next(request)
