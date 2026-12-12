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
            raise AuthenticationException("Forbidden: Access token is missing")

        payload = TokenModule.decode_access_token(accessToken)
        userId: int = payload["data"]["userId"]
        tokenClientId = payload["data"].get("clientId", "").strip()
        tokenLoginTime = payload["data"].get("loginTime", 0.0)
        request.state.userId = userId

        if tokenClientId != request.state.clientId:
            raise AuthenticationException("Forbidden: Client invalid.")

        if not await userLoginCache.check_client(
            userId, request.state.clientId, tokenLoginTime
        ):
            raise AuthenticationException("Forbidden: Token revoked.")

        userCache = await userDataCache.get_user(userId)
        if not userCache:
            raise AuthenticationException("Forbidden: User not found.")

        if not userCache["isActive"]:
            raise AuthenticationException("Forbidden: User is inactive.")
        request.state.user = userCache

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
