"""상담 기록 조회, AI 응답 및 저장 흐름을 등록한다."""

import logging
import sqlite3
from time import perf_counter

from fastapi import Header, Request
from fastapi.concurrency import run_in_threadpool

from .auth import Auth
from .business import prompt_context, store_exists
from .http_support import (
    error, event, session_token, sqlite_failure_fields,
)
from .membership import ensure_store_access
from .provider import (
    ProviderError,
    RESPONSE_LABELS,
    automatic_response,
)
from .schemas import Question
from .store import (
    ChatStore,
    ai_allowed,
    chat_record,
    connect,
    reserve_live_call,
)


PROVIDER_STATUS = {
    "AI_TIMEOUT": 504,
    "AI_RATE_LIMIT": 429,
    "AI_UNAVAILABLE": 502,
    "AI_INPUT_LIMIT": 422,
}


def register_chat_routes(app, path, settings):
    """앱 인스턴스별 동시 상담 보호 및 상담 API를 등록한다."""
    active_users = set()

    # Every history query is scoped to the authenticated user and selected
    # store.
    @app.get("/api/me/chats")
    def history(
        request: Request,
        store_id: int | None = None,
        authorization: str | None = Header(default=None),
    ):
        # 인증된 사용자와 매장 범위의 상담 이력을 조회한다.
        with connect(path) as db:
            uid = Auth(db).require_user(session_token(authorization))
            if store_id is not None and (
                not 0 < store_id <= 9223372036854775807
                or not store_exists(db, store_id)
            ):
                return error(request, 'STORE_NOT_FOUND', 404)
            if store_id is not None:
                ensure_store_access(db, uid, store_id)
            return [
                chat_record(row)
                for row in ChatStore(db).list_for_user(uid, store_id=store_id)
            ]

    def authenticate(token: str) -> int:
        """상담 전 요청자를 확인하고 AI 호출 전에 DB 연결을 닫는다."""
        with connect(path) as db:
            return Auth(db).require_user(token)

    def can_use_live(uid: int) -> bool:
        """사용자가 실제 AI 이용 권한을 갖는지 확인한다."""
        with connect(path) as db:
            return ai_allowed(db, uid, settings)

    def load_chat(uid: int, submission_id: str | None, sid: int | None):
        """이미 저장한 제출 또는 승인된 최근 문맥을 한 스냅샷에서 조회한다."""
        with connect(path) as db:
            db.execute("BEGIN")
            if sid is not None:
                ensure_store_access(db, uid, sid)
            store = ChatStore(db)
            context = prompt_context(db, sid) if sid is not None else None
            if sid is not None and context is None:
                return None, [], None, None, False
            saved = (
                store.find_submission(uid, submission_id)
                if submission_id is not None
                else None
            )
            if saved is not None:
                return saved, [], context, store.scope_for_chat(saved[0]), True
            return (
                None,
                store.list_for_user(uid, recent=3, store_id=sid),
                context,
                None,
                True,
            )

    def save_chat(
        token: str,
        uid: int,
        question: str,
        answer: str,
        submission_id: str | None,
        sid: int | None,
    ):
        """AI 호출 후 권한을 재검증하고 상담·공유·제출 정보를 함께 저장한다."""
        with connect(path) as db:
            db.execute("BEGIN IMMEDIATE")
            if Auth(db).require_user(token) != uid:
                raise PermissionError("authentication required")
            if sid is not None:
                ensure_store_access(db, uid, sid)
            return ChatStore(db).save(
                uid, question, answer, submission_id, store_id=sid
            )

    @app.post("/api/chat")
    async def chat(
        body: Question,
        request: Request,
        authorization: str | None = Header(default=None),
    ):
        # 질문 검증, AI 응답 또는 자동 응답, 저장을 조정한다.
        token = session_token(authorization)
        uid = await run_in_threadpool(authenticate, token)
        question = body.question.strip()
        if not question:
            event(request, "input_invalid")
            return error(request, "INVALID_INPUT", 422)
        if body.store_id is not None and not body.share_with_store:
            return error(request, 'STORE_SHARE_REQUIRED', 422)
        if body.store_id is None and body.share_with_store:
            return error(request, 'INVALID_INPUT', 422)
        if uid in active_users:
            return error(request, "CHAT_IN_PROGRESS", 409)

        submission_id = (
            str(body.submission_id) if body.submission_id is not None else None
        )
        # This lock is scoped to the configured single server process, not a
        # distributed lock.
        active_users.add(uid)
        try:
            saved, rows, context, saved_scope, exists = (
                await run_in_threadpool(
                    load_chat, uid, submission_id, body.store_id
                )
            )
            if not exists:
                return error(request, 'STORE_NOT_FOUND', 404)
            if saved is not None:
                if saved[2] != question or saved_scope != body.store_id:
                    return error(request, "SUBMISSION_CONFLICT", 409)
                event(request, "chat_replayed", user_id=uid, chat_id=saved[0])
                result = {
                    "answer": saved[3],
                    "chat_id": saved[0],
                    "chat": chat_record(saved),
                    "request_id": request.state.request_id,
                }
                if settings.fallback_enabled:
                    result["response_source"] = "saved"
                return result

            fallback_reason = None
            if settings.fallback_enabled:
                if settings.mode == "mock":
                    fallback_reason = "AUTO_MODE"
                elif not settings.key_ready:
                    fallback_reason = "AI_KEY_NOT_CONFIGURED"
            if settings.live_max_calls:
                if (
                    not settings.admin_managed
                    and uid not in settings.live_user_ids
                ):
                    return error(request, "AI_LIVE_NOT_ALLOWED", 403)
                if fallback_reason:
                    if not await run_in_threadpool(can_use_live, uid):
                        return error(request, "AI_LIVE_NOT_ALLOWED", 403)
                else:
                    reserved = await run_in_threadpool(
                        reserve_live_call,
                        path,
                        uid,
                        settings.live_max_calls,
                        settings.admin_managed,
                    )
                    if reserved is None:
                        return error(request, "AI_LIVE_NOT_ALLOWED", 403)
                    if not reserved:
                        if not settings.fallback_enabled:
                            return error(request, "AI_BUDGET_EXHAUSTED", 429)
                        fallback_reason = "AI_BUDGET_EXHAUSTED"
            response_source = "ai" if settings.mode == "live" else "mock"
            if fallback_reason is None:
                event(request, "ai_call_start", user_id=uid)
                start = perf_counter()
                try:
                    answer = await app.state.provider(
                        question, rows, context=context
                    )
                except ProviderError as exc:
                    event(
                        request,
                        "ai_call_failure",
                        logging.WARNING,
                        user_id=uid,
                        code=exc.code,
                        elapsed_ms=round((perf_counter() - start) * 1000, 3),
                    )
                    if (
                        settings.fallback_enabled
                        and settings.mode == "live"
                        and exc.code in {
                            "AI_TIMEOUT",
                            "AI_RATE_LIMIT",
                            "AI_UNAVAILABLE",
                        }
                    ):
                        fallback_reason = exc.code
                    else:
                        headers = (
                            {"Retry-After": str(exc.retry_after)}
                            if exc.retry_after is not None
                            else None
                        )
                        return error(
                            request,
                            exc.code,
                            PROVIDER_STATUS[exc.code],
                            headers,
                        )
                else:
                    event(
                        request,
                        "ai_call_success",
                        user_id=uid,
                        elapsed_ms=round((perf_counter() - start) * 1000, 3),
                    )
            if fallback_reason is not None:
                response_source = "automatic"
                answer = automatic_response(question, context)
                event(
                    request,
                    "automatic_response",
                    user_id=uid,
                    code=fallback_reason,
                )
            if settings.fallback_enabled:
                # The server adds the label before saving, so refresh and
                # replay
                # retain the original label without rewriting historical rows
                # or
                # introducing a database schema migration.
                answer = RESPONSE_LABELS[response_source] + "\n" + answer

            try:
                row = await run_in_threadpool(
                    save_chat,
                    token,
                    uid,
                    question,
                    answer,
                    submission_id,
                    body.store_id,
                )
            except sqlite3.Error as exc:
                event(
                    request, "db_save_failure", logging.WARNING,
                    user_id=uid, **sqlite_failure_fields(exc),
                )
                return error(request, "DB_UNAVAILABLE", 503)
            event(request, "db_save_success", user_id=uid, chat_id=row[0])
            result = {
                "answer": answer,
                "chat_id": row[0],
                "chat": chat_record(row),
                "request_id": request.state.request_id,
            }
            if settings.fallback_enabled:
                result["response_source"] = response_source
            return result
        finally:
            active_users.remove(uid)
