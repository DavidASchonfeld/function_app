"""Builds the FastAPI app that serves every HTTP request to this Function App.

To add endpoints:
  1. Create a new file in api/routers/ that defines `router = APIRouter()`.
  2. Import it below and add it to ROUTERS.

The built website (static/, written there by the frontend build) is served at "/".
"""

from pathlib import Path

from fastapi import FastAPI
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles

from api.routers import agents, hello

# Every router listed here is served under /api (e.g. /api/hello).
ROUTERS = [
    hello.router,
    agents.router,
]

# The built frontend. Only exists after a frontend build (npm start or npm run build in website/).
STATIC_DIR = Path(__file__).parent.parent / "static"

# Shown at "/" when there's no build yet, instead of a bare {"detail":"Not Found"}.
# Happens when only the Function App was started (npm run functions, or F5 in VS Code).
NOT_BUILT_PAGE = """<!doctype html>
<title>Website not built yet</title>
<body style="font-family: system-ui, sans-serif; max-width: 40rem; margin: 3rem auto; line-height: 1.6">
<h1>The website hasn't been built yet</h1>
<p>The API is running (try <a href="/api/agents">/api/agents</a>), but there's no website to show.</p>
<p>Stop this (Ctrl+C), then in a terminal in the <code>website/</code> folder run <code>npm start</code>.
It builds the website and starts everything. Or run <code>npm run dev</code> and open
<a href="http://localhost:5173">http://localhost:5173</a>.</p>
</body>
"""


def show_not_built_page() -> HTMLResponse:
    return HTMLResponse(NOT_BUILT_PAGE)


def create_fastapi_app() -> FastAPI:
    """Create the FastAPI app and plug in all routers."""
    fastapi_app = FastAPI(title="function-one")
    for router in ROUTERS:
        fastapi_app.include_router(router, prefix="/api")

    # Mounted last so /api and /docs are matched first. When there's no build, the API still runs
    # on its own (e.g. while the frontend runs on its own dev server) and "/" explains what to do.
    if STATIC_DIR.is_dir():
        fastapi_app.mount("/", StaticFiles(directory=STATIC_DIR, html=True), name="website")
    else:
        fastapi_app.add_api_route("/", show_not_built_page, include_in_schema=False)
    return fastapi_app


fastapi_app = create_fastapi_app()
