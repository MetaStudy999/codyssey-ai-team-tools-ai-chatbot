import json
import logging
import sqlite3
import uuid
from contextlib import asynccontextmanager
from datetime import datetime, timezone
from pathlib import Path
from time import perf_counter

import httpx
from fastapi import FastAPI, Header, Request
from fastapi.concurrency import run_in_threadpool
from fastapi.exceptions import RequestValidationError
from fastapi.responses import FileResponse, JSONResponse
from pydantic import BaseModel, ConfigDict, Field

from .auth import Auth
from .provider import AsyncProvider, ProviderError, mock_response
from .settings import Settings
from .store import ChatStore, chat_record, connect, initialize, reserve_live_call

WEB = Path(__file__).with_name("web")
LOG = logging.getLogger("uvicorn.error.chatbot")
PROVIDER_STATUS = {"AI_TIMEOUT": 504, "AI_RATE_LIMIT": 429, "AI_UNAVAILABLE": 502, "AI_INPUT_LIMIT": 422}
CSP = "default-src 'none'; script-src 'self'; style-src 'self'; img-src 'self' data:; connect-src 'self'; frame-ancestors 'none'; base-uri 'none'; form-action 'self'"


class Credentials(BaseModel):
    model_config = ConfigDict(extra="forbid")
    name: str = Field(min_length=1, max_length=64)
    password: str = Field(min_length=1, max_length=128)


class Question(BaseModel):
    model_config = ConfigDict(extra="forbid")
    question: str = Field(min_length=1, max_length=2000)
    submission_id: uuid.UUID | None = None


def session_token(authorization):
    scheme, _, token = (authorization or "").partition(" ")
    return token if scheme.lower() == "bearer" else ""


def event(request, name, level=logging.INFO, **fields):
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


def create_app(settings: Settings | None = None, *, transport: httpx.AsyncBaseTransport | None = None):
    settings = Settings.from_env() if settings is None else settings
    path = settings.db_path.resolve()
    active_users = set()
    if settings.mode == "mock":
        if transport is not None and not isinstance(transport, httpx.MockTransport):
            raise ValueError("Mock mode requires a mock transport")
        transport = transport if transport is not None else httpx.MockTransport(mock_response)

    @asynccontextmanager
    async def lifespan(app):
        await run_in_threadpool(initialize, path)
        async with httpx.AsyncClient(transport=transport, trust_env=False) as client:
            if settings.mode == "mock":
                endpoint, model, key = "https://chat.example.invalid/chat", "mock", "offline-fixture"
            else:
                endpoint, model, key = settings.endpoint, settings.model, settings.key
            app.state.provider = AsyncProvider(client, endpoint, model, key, settings.deadline, guarded=bool(settings.live_max_calls))
            yield

    app = FastAPI(title="B7-1 AI Chatbot", lifespan=lifespan, docs_url=None, redoc_url=None)

    @app.middleware("http")
    async def record_request(request: Request, call_next):
        request.state.request_id = uuid.uuid4().hex
        start = perf_counter()
        event(request, "request_received", method=request.method)
        status = 500
        try:
            response = await call_next(request)
            status = response.status_code
            response.headers["X-Request-ID"] = request.state.request_id
            response.headers["Cache-Control"] = "no-store"
            response.headers["X-Content-Type-Options"] = "nosniff"
            response.headers["Content-Security-Policy"] = CSP
            response.headers["Referrer-Policy"] = "no-referrer"
            return response
        finally:
            route = request.scope.get("route")
            event(request, "request_finished", route=getattr(route, "path", None), status=status,
                  elapsed_ms=round((perf_counter() - start) * 1000, 3))

    @app.exception_handler(RequestValidationError)
    async def invalid(request: Request, _exc):
        event(request, "input_invalid")
        return error(request, "INVALID_INPUT", 422)

    @app.exception_handler(PermissionError)
    async def unauthorized(request: Request, _exc):
        event(request, "auth_failure")
        return error(request, "AUTH_REQUIRED", 401, {"WWW-Authenticate": "Bearer"})

    @app.exception_handler(sqlite3.Error)
    async def db_error(request: Request, _exc):
        event(request, "db_failure", logging.WARNING)
        return error(request, "DB_UNAVAILABLE", 503)

    @app.get("/")
    def index():
        return FileResponse(WEB / "chat.html", media_type="text/html")

    @app.get("/chat.js", include_in_schema=False)
    def script():
        return FileResponse(WEB / "chat.js", media_type="text/javascript")

    @app.get("/chat.css", include_in_schema=False)
    def style():
        return FileResponse(WEB / "chat.css", media_type="text/css")

    @app.get("/healthz")
    def health():
        return {"status": "ok"}

    @app.get("/readyz")
    def ready():
        with connect(path) as db:
            db.execute("SELECT id FROM users LIMIT 1").fetchone()
        return {"status": "ready"}

    @app.post("/api/auth/register", status_code=201)
    def register(body: Credentials, request: Request):
        try:
            with connect(path) as db:
                uid = Auth(db).register(body.name, body.password)
        except ValueError:
            return error(request, "INVALID_INPUT", 422)
        except sqlite3.IntegrityError as exc:
            if exc.sqlite_errorcode != sqlite3.SQLITE_CONSTRAINT_UNIQUE:
                raise
            return error(request, "REGISTRATION_CONFLICT", 409)
        return {"user_id": uid}

    @app.post("/api/auth/login")
    def login(body: Credentials):
        with connect(path) as db:
            token = Auth(db, ttl=settings.session_seconds).login(body.name, body.password)
        return {"access_token": token, "token_type": "bearer"}

    @app.post("/api/auth/logout", status_code=204)
    def logout(authorization: str | None = Header(default=None)):
        with connect(path) as db:
            Auth(db).logout(session_token(authorization))

    @app.get("/api/me/chats")
    def history(authorization: str | None = Header(default=None)):
        with connect(path) as db:
            uid = Auth(db).require_user(session_token(authorization))
            return [chat_record(row) for row in ChatStore(db).list_for_user(uid)]

    def authenticate(token):
        with connect(path) as db:
            return Auth(db).require_user(token)

    def load_chat(uid, submission_id):
        with connect(path) as db:
            store = ChatStore(db)
            saved = store.find_submission(uid, submission_id) if submission_id is not None else None
            if saved is not None:
                return saved, []
            return None, store.list_for_user(uid, recent=3)

    def save_chat(token, uid, question, answer, submission_id):
        with connect(path) as db:
            db.execute("BEGIN IMMEDIATE")
            if Auth(db).require_user(token) != uid:
                raise PermissionError("authentication required")
            return ChatStore(db).save(uid, question, answer, submission_id)

    @app.post("/api/chat")
    async def chat(body: Question, request: Request, authorization: str | None = Header(default=None)):
        token = session_token(authorization)
        uid = await run_in_threadpool(authenticate, token)
        question = body.question.strip()
        if not question:
            event(request, "input_invalid")
            return error(request, "INVALID_INPUT", 422)
        if uid in active_users:
            return error(request, "CHAT_IN_PROGRESS", 409)

        submission_id = str(body.submission_id) if body.submission_id is not None else None
        active_users.add(uid)
        try:
            saved, rows = await run_in_threadpool(load_chat, uid, submission_id)
            if saved is not None:
                if saved[2] != question:
                    return error(request, "SUBMISSION_CONFLICT", 409)
                event(request, "chat_replayed", user_id=uid, chat_id=saved[0])
                return {"answer": saved[3], "chat_id": saved[0], "chat": chat_record(saved),
                        "request_id": request.state.request_id}

            if settings.live_max_calls:
                if uid not in settings.live_user_ids:
                    return error(request, "AI_LIVE_NOT_ALLOWED", 403)
                if not await run_in_threadpool(reserve_live_call, path, uid, settings.live_max_calls):
                    return error(request, "AI_BUDGET_EXHAUSTED", 429)
            event(request, "ai_call_start", user_id=uid)
            start = perf_counter()
            try:
                answer = await app.state.provider(question, rows)
            except ProviderError as exc:
                event(request, "ai_call_failure", logging.WARNING, user_id=uid, code=exc.code,
                      elapsed_ms=round((perf_counter() - start) * 1000, 3))
                headers = {"Retry-After": str(exc.retry_after)} if exc.retry_after is not None else None
                return error(request, exc.code, PROVIDER_STATUS[exc.code], headers)
            event(request, "ai_call_success", user_id=uid,
                  elapsed_ms=round((perf_counter() - start) * 1000, 3))

            try:
                row = await run_in_threadpool(save_chat, token, uid, question, answer, submission_id)
            except sqlite3.Error:
                event(request, "db_save_failure", logging.WARNING, user_id=uid)
                return error(request, "DB_UNAVAILABLE", 503)
            event(request, "db_save_success", user_id=uid, chat_id=row[0])
            return {"answer": answer, "chat_id": row[0], "chat": chat_record(row),
                    "request_id": request.state.request_id}
        finally:
            active_users.remove(uid)

    return app
