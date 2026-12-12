from typing import Annotated, Any

from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.api_role.role_service import RoleService
from app.depends.request_depends import RequestDepends, RequestState
from app.postgres.postgres_connection import PostgresConnection

role_controller = APIRouter(
    prefix="/role",
    tags=["Role"],
    dependencies=[
        Depends(RequestDepends.guard_token),
        Depends(RequestDepends.guard_user),
        Depends(RequestDepends.guard_root),
    ],
)
role_service = RoleService()


@role_controller.get("/pagination")
async def role_pagination(
    page: int,
    limit: int,
    state: Annotated[RequestState, Depends(RequestDepends.state)],
    db: Annotated[AsyncSession, Depends(PostgresConnection.get_db)],
) -> dict[str, Any]:
    return await role_service.role_pagination(db, page, limit)
