from typing import Annotated

from fastapi import Depends, HTTPException, Request, status

from app.depends.request_depends import UserState


def get_current_user(request: Request) -> UserState:
    user: UserState | None = getattr(request.state, "user", None)

    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Unauthorized",
        )

    return user


async def guard_root(user: Annotated[UserState, Depends(get_current_user)]):
    if user.get("userType") != 0 or user.get("isActive") != 1:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Forbidden: ROOT only",
        )

    return user


async def guard_user(user: Annotated[UserState, Depends(get_current_user)]):
    if user.get("isActive") != 1:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Forbidden: USER only",
        )

    return user
