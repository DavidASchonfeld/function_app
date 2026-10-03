"""Entry point Azure looks for. It only wires things together; the code lives elsewhere.

- Website/API endpoints: api/ (FastAPI)
- The website's files, served without a key: public_files.py
- Other triggers (timers, queues, ...): triggers/
"""

import azure.functions as func

import public_files
from api.main import fastapi_app

# The name of the function that sends requests to FastAPI. It MUST come after the names in
# public_files.py in alphabetical order: when several routes match a request, Azure uses the function
# whose name comes first alphabetically (tested: names, not route order or how specific a route is,
# decide it). This one matches every address, so if it came first, the public routes would never be used.
FASTAPI_FUNCTION_NAME = "website_and_api"

# Sends every HTTP request to FastAPI, which decides which endpoint handles it.
# FUNCTION auth: callers must pass a function key (?code=...) when running in Azure.
function_app = func.AsgiFunctionApp(
    app=fastapi_app,
    http_auth_level=func.AuthLevel.FUNCTION,
    function_name=FASTAPI_FUNCTION_NAME,
)

# Except the built website's files (/assets/..., /favicon.svg): browsers can't send the key with
# those, so they're served without one. See public_files.py for why that's safe.
function_app.register_functions(public_files.blueprint)
