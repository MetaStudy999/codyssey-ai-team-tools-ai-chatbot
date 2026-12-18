"""HTTP 인증 값, 오류 응답과 요청 추적 로그의 공통 기능을 제공한다."""

import json
import logging
from datetime import datetime, timezone

from fastapi.responses import JSONResponse


LOG = logging.getLogger("uvicorn.error.chatbot")


def session_token(authorization):
    """Bearer 인증 값을 추출한다. 쿠키 세션도 같은 형식을 사용한다."""
    scheme, _, token = (authorization or "").partition(" ")
    return token if scheme.lower() == "bearer" else ""


def event(request, name, level=logging.INFO, **fields):
    """질문, 답변, 비밀값 없이 요청 추적 정보를 기록한다."""
    LOG.log(
        level,
        json.dumps({
            "time": (
                datetime.now(timezone.utc).isoformat(timespec="milliseconds")
            ),
            "request_id": request.state.request_id,
            "event": name,
            **fields,
        }),
    )


def error(request, code, status, headers=None):
    """오류 코드와 요청 식별자가 포함된 HTTP 응답을 생성한다."""
    return JSONResponse(
        {"detail": code, "request_id": request.state.request_id},
        status_code=status,
        headers=headers,
    )
