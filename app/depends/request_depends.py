from typing import Annotated, TypedDict

from fastapi import Depends, Request
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from app.core.exception import AuthenticationException
from app.module.token_module import TokenModule
from app.redis.cache.user_data_cache import userDataCache
from app.redis.cache.user_login_cache import userLoginCache


class UserState(TypedDict):
    id: int
    userType: int
    isActive: int


class RequestState(TypedDict):
    clientId: str
    ip: str
    userId: int | None
    user: UserState | None


access_token_scheme = HTTPBearer(
    scheme_name="access-token",
    bearerFormat="JWT",
    description="JWT access token",
)


class RequestDepends:
    @staticmethod
    async def guard_token(
        request: Request,
        credentials: Annotated[
            HTTPAuthorizationCredentials, Depends(access_token_scheme)
        ],
    ):
        accessToken = credentials.credentials
        if not accessToken:
            raise AuthenticationException("Access token is missing")

        payload = TokenModule.decode_access_token(accessToken)
        userId: int = payload["data"]["userId"]
        tokenClientId = payload["data"].get("clientId", "").strip()
        tokenLoginTime = payload["data"].get("loginTime", 0.0)
        request.state.userId = userId

        if tokenClientId != request.state.clientId:
            raise AuthenticationException(
                "Token invalid: ClientID does not match token."
            )

        if not await userLoginCache.check_client(
            userId, request.state.clientId, tokenLoginTime
        ):
            raise AuthenticationException("Token invalid: Token revoked.")

        userCache = await userDataCache.get_user(userId)
        if not userCache or not userCache["isActive"]:
            raise AuthenticationException("User is inactive.")
        request.state.user = userCache

    @staticmethod
    async def guard_user(request: Request):
        if not getattr(request.state, "user", None):
            raise AuthenticationException("Forbidden: User is not found.")
        if not request.state.user["isActive"]:
            raise AuthenticationException("Forbidden: User is inactive.")

    @staticmethod
    async def guard_root(request: Request):
        if request.state.user["userType"] != 0:
            raise AuthenticationException("Forbidden: User is not root.")

    @staticmethod
    def state(request: Request) -> RequestState:
        return {
            "clientId": request.state.clientId,
            "ip": request.state.ip,
            "userId": request.state.userId,
            "user": getattr(request.state, "user", None),
        }
