"""Shared request correlation and HTTP error responses."""

import json
import logging
from datetime import datetime, timezone

from fastapi.responses import JSONResponse


LOG = logging.getLogger("uvicorn.error.chatbot")
CSP = "default-src 'none'; script-src 'self'; style-src 'self'; img-src 'self' data:; connect-src 'self'; frame-ancestors 'none'; base-uri 'none'; form-action 'self'"


def session_token(authorization):
    """Extract the Bearer credential; cookie middleware supplies the same contract."""
    scheme, _, token = (authorization or "").partition(" ")
    return token if scheme.lower() == "bearer" else ""


def event(request, name, level=logging.INFO, **fields):
    """Write correlation metadata; never send question text, answers or credentials."""
    LOG.log(level, json.dumps({
        "time": datetime.now(timezone.utc).isoformat(timespec="milliseconds"),
        "request_id": request.state.request_id,
        "event": name,
        **fields,
    }))


def error(request, code, status, headers=None):
    return JSONResponse(
        {"detail": code, "request_id": request.state.request_id},
        status_code=status,
        headers=headers,
    )
