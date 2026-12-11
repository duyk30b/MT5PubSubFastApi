from typing import TypedDict

from fastapi import Request


class UserState(TypedDict):
    id: int
    userType: int
    isActive: int


class RequestState(TypedDict):
    clientId: str
    ip: str
    userId: int | None
    user: UserState | None


class RequestDepends:
    @staticmethod
    def state(request: Request) -> RequestState:
        return {
            "clientId": request.state.clientId,
            "ip": request.state.ip,
            "userId": request.state.userId,
            "user": getattr(request.state, "user", None),
        }
