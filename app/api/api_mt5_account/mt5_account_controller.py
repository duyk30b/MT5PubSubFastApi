from typing import Annotated, Any

from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.api_mt5_account.mt5_account_request import (
    Mt5AccountCreateBody,
    Mt5AccountQuery,
    Mt5AccountUpdateBody,
)
from app.api.api_mt5_account.mt5_account_service import Mt5AccountService
from app.depends.request_depends import RequestDepends, RequestState
from app.postgres.postgres_connection import PostgresConnection

mt5_account_controller = APIRouter(
    prefix="/mt5_account",
    tags=["MT5 Account"],
    dependencies=[
        Depends(RequestDepends.guard_token),
        Depends(RequestDepends.guard_user),
    ],
)
mt5_account_service = Mt5AccountService()


@mt5_account_controller.get("/list")
async def mt5_account_list(
    state: Annotated[RequestState, Depends(RequestDepends.state)],
    db: Annotated[AsyncSession, Depends(PostgresConnection.get_db)],
) -> dict[str, Any]:
    return await mt5_account_service.mt5_account_list(
        db=db,
    )


@mt5_account_controller.get("/get_one")
async def mt5_account_get_one(
    state: Annotated[RequestState, Depends(RequestDepends.state)],
    query: Annotated[Mt5AccountQuery, Depends(Mt5AccountQuery.load_query)],
    db: Annotated[AsyncSession, Depends(PostgresConnection.get_db)],
) -> dict[str, Any]:
    return await mt5_account_service.mt5_account_get_one(
        db=db,
        query=query,
    )


@mt5_account_controller.post(
    "/create", dependencies=[Depends(RequestDepends.guard_root)]
)
async def mt5_account_create(
    body: Mt5AccountCreateBody,
    state: Annotated[RequestState, Depends(RequestDepends.state)],
    db: Annotated[AsyncSession, Depends(PostgresConnection.get_db)],
) -> dict[str, Any]:
    return await mt5_account_service.mt5_account_create(
        db=db,
        body=body,
    )


@mt5_account_controller.post(
    "/update/{mt5_account_id}", dependencies=[Depends(RequestDepends.guard_root)]
)
async def mt5_account_update(
    mt5_account_id: int,
    body: Mt5AccountUpdateBody,
    state: Annotated[RequestState, Depends(RequestDepends.state)],
    db: Annotated[AsyncSession, Depends(PostgresConnection.get_db)],
) -> dict[str, Any]:
    return await mt5_account_service.mt5_account_update(
        db=db,
        mt5_account_id=mt5_account_id,
        body=body,
    )
