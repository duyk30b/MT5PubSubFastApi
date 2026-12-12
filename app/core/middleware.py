import logging
import time as time_module
from collections.abc import Awaitable, Callable
from datetime import UTC, datetime

from fastapi import Request, Response
from starlette.middleware.base import BaseHTTPMiddleware

from app.core.exception import AppExceptionHandler

logger = logging.getLogger(__name__)


class AppMiddleware(BaseHTTPMiddleware):
    async def dispatch(
        self, request: Request, call_next: Callable[[Request], Awaitable[Response]]
    ):
        if request.method == "OPTIONS" or request.url.path in [
            "/health",
            "/docs",
            "/redoc",
            "/openapi.json",
        ]:
            return await call_next(request)

        clientId = request.headers.get("X-Client-Id", "").strip()
        # authorization = request.headers.get("Authorization", "")

        request.state.clientId = clientId
        request.state.ip = request.client.host if request.client else ""
        request.state.userId = None
        time_start_second = time_module.time()
        time_start_string = datetime.fromtimestamp(time_start_second, UTC).isoformat()

        # TODO: Throttle login attempts to prevent brute-force attacks
        # TODO: Block IP
        # TODO: Log: pprint or log to file or log to ELK stack

        try:
            # if authorization.startswith("Bearer "):
            #     accessToken = authorization.replace("Bearer ", "", 1).strip()

            response = await call_next(request)
            time_end_second = time_module.time()
            time_end_string = datetime.fromtimestamp(time_end_second, UTC).isoformat()
            duration = time_end_second - time_start_second
            response.headers["X-Time-Start"] = time_start_string
            response.headers["X-Time-Duration"] = str(duration * 1000) + "ms"
            response.headers["X-Time-End"] = time_end_string
            logger.info(
                f"{request.method} | {request.url} | {request.state.ip} | {request.state.userId} - {duration:.3f}s"
            )
            return response
        except Exception as exc:
            return AppExceptionHandler.build_response(request, exc)
