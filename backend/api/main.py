"""Builds the FastAPI app that serves every HTTP request to this Function App.

To add endpoints:
  1. Create a new file in api/routers/ that defines `router = APIRouter()`.
  2. Import it below and add it to ROUTERS.
"""

from fastapi import FastAPI

from api.routers import hello

# Every router listed here is served under /api (e.g. /api/hello).
ROUTERS = [
    hello.router,
]


def create_fastapi_app() -> FastAPI:
    """Create the FastAPI app and plug in all routers."""
    fastapi_app = FastAPI(title="function-one")
    for router in ROUTERS:
        fastapi_app.include_router(router, prefix="/api")
    return fastapi_app


fastapi_app = create_fastapi_app()
