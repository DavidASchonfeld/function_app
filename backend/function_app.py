"""Entry point Azure looks for. It only wires things together; the code lives elsewhere.

- Website/API endpoints: api/ (FastAPI)
- Other triggers (timers, queues, ...): triggers/
"""

import azure.functions as func

from api.main import fastapi_app

# Sends every HTTP request to FastAPI, which decides which endpoint handles it.
# FUNCTION auth: callers must pass a function key (?code=...) when running in Azure.
function_app = func.AsgiFunctionApp(
    app=fastapi_app,
    http_auth_level=func.AuthLevel.FUNCTION,
)
