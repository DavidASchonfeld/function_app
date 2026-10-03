"""Serves the built website's files (JavaScript, CSS, fonts, icon) WITHOUT a function key.

Why this exists: the Function App requires a key on every request (AuthLevel.FUNCTION in
function_app.py). Opening the site as /?code=<key> sends the key for the page itself, but the
browser then fetches the page's files (/assets/..., /favicon.svg) as separate requests, and a
browser can't add the key to those. In Azure they were rejected (401 Unauthorized), so the page
stayed blank.

So these two routes are ANONYMOUS (no key needed). That's safe: they only hand out the public
website code that every visitor's browser downloads anyway; no data and no secrets. The page itself
("/") and every /api endpoint still need the key, because they go through FastAPI (api/main.py).

How it connects: function_app.py registers this Blueprint (a group of extra functions). When several
functions' routes match a request, Azure uses the one whose NAME comes first alphabetically. So these
functions' names start with "public_", which comes before FastAPI's function ("website_and_api" in
function_app.py); otherwise FastAPI's catch-all route would take these requests too, and they'd need
the key again. Keep that order if you rename anything.
If the key requirement is removed later (ANONYMOUS for everything), this file can be deleted:
FastAPI already serves the same files (see STATIC_DIR in api/main.py).
"""

import mimetypes
from pathlib import Path

import azure.functions as func

from api.main import STATIC_DIR

ASSETS_DIR = STATIC_DIR / "assets"
FAVICON_FILE = STATIC_DIR / "favicon.svg"

# Built asset names contain a code based on their content (e.g. index-CXglXxBT.js), so a changed file
# always gets a new name. Browsers can therefore keep them for a year without ever showing an old copy.
ASSET_CACHE_SECONDS = 365 * 24 * 60 * 60
# The icon's name never changes, so browsers should check for a new one daily.
FAVICON_CACHE_SECONDS = 24 * 60 * 60

blueprint = func.Blueprint()


def file_response(file: Path, cache_seconds: int) -> func.HttpResponse:
    """Send one file with the right content type (so the browser knows it's JavaScript, CSS, a font, ...)."""
    content_type, _ = mimetypes.guess_type(file.name)
    return func.HttpResponse(
        body=file.read_bytes(),
        mimetype=content_type or "application/octet-stream",
        headers={"Cache-Control": f"public, max-age={cache_seconds}"},
    )


def not_found() -> func.HttpResponse:
    return func.HttpResponse("Not found", status_code=404)


@blueprint.function_name("public_website_files")
@blueprint.route(route="assets/{*file_path}", methods=["GET"], auth_level=func.AuthLevel.ANONYMOUS)
def website_assets(req: func.HttpRequest) -> func.HttpResponse:
    """GET /assets/<file>: one of the built website's files from static/assets/."""
    requested = (ASSETS_DIR / req.route_params.get("file_path", "")).resolve()
    # Only files inside static/assets/. A request like /assets/../../local.settings.json resolves to
    # a path outside that folder and is refused, so nothing else on the server can be read this way.
    if not requested.is_relative_to(ASSETS_DIR.resolve()) or not requested.is_file():
        return not_found()
    return file_response(requested, ASSET_CACHE_SECONDS)


@blueprint.function_name("public_favicon")
@blueprint.route(route="favicon.svg", methods=["GET"], auth_level=func.AuthLevel.ANONYMOUS)
def website_favicon(req: func.HttpRequest) -> func.HttpResponse:
    """GET /favicon.svg: the browser-tab icon."""
    if not FAVICON_FILE.is_file():
        return not_found()
    return file_response(FAVICON_FILE, FAVICON_CACHE_SECONDS)
