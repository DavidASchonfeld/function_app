"""The /api/hello endpoint."""

import logging

from fastapi import APIRouter
from fastapi.responses import PlainTextResponse

router = APIRouter(tags=["hello"])


@router.get("/hello", response_class=PlainTextResponse)
def hello(name: str = "world") -> str:
    """Greet `name`, e.g. GET /api/hello?name=David returns "Hello, David!"."""
    logging.info("hello called with name=%s", name)
    return f"Hello, {name}!"
