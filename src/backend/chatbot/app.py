import json
import hmac
import logging
import sqlite3
import uuid
from contextlib import asynccontextmanager
from datetime import datetime, timezone
from pathlib import Path
from time import perf_counter, time

import httpx
from fastapi import FastAPI, Header, Query, Request, Path as ApiPath
from fastapi.concurrency import run_in_threadpool
from fastapi.exceptions import RequestValidationError
from fastapi.responses import FileResponse, JSONResponse
from pydantic import BaseModel, ConfigDict, Field, StrictBool, StrictInt

from .auth import Auth
from . import repositories as repo
from .browser_sessions import browser_session, cookie_options, csrf_value, login_browser, same_origin
from .business import register_business_routes, prompt_context, store_exists
from .admin_overview import register_admin_overview
from .admin_search import register_admin_search
from .admin_sql import register_admin_sql
from .api_catalog import register_api_catalog
from .provider import AsyncProvider, ProviderError, mock_response, automatic_response, RESPONSE_LABELS
from .settings import Settings
from .release_backup import prepare_release_database
from .shops import register_shop_routes, shop_for_owner
from .store import ChatStore, chat_record, connect, initialize, reserve_live_call, is_admin, effective_cap, ai_allowed
from .membership import (Signup, apply_signup, account, initialize_members,
                         register_membership_routes, ensure_store_access)

WEB = Path(__file__).resolve().parents[2] / "frontend"
LOG = logging.getLogger("uvicorn.error.chatbot")
PROVIDER_STATUS = {"AI_TIMEOUT": 504, "AI_RATE_LIMIT": 429, "AI_UNAVAILABLE": 502, "AI_INPUT_LIMIT": 422}
CSP = "default-src 'none'; script-src 'self'; style-src 'self'; img-src 'self' data:; connect-src 'self'; frame-ancestors 'none'; base-uri 'none'; form-action 'self'"


class Credentials(BaseModel):
    model_config = ConfigDict(extra="forbid")
    name: str = Field(min_length=1, max_length=64)
    password: str = Field(min_length=1, max_length=128)


class AdminClaim(BaseModel):
    model_config = ConfigDict(extra="forbid")
    setup_token: str = Field(min_length=1, max_length=512)


class Approval(BaseModel):
    model_config = ConfigDict(extra="forbid")
    allowed: StrictBool


class Limit(BaseModel):
    model_config = ConfigDict(extra="forbid")
    cap: StrictInt = Field(ge=0, le=100)


class Question(BaseModel):
    model_config = ConfigDict(extra="forbid")
    question: str = Field(min_length=1, max_length=2000)
    submission_id: uuid.UUID | None = None
    store_id: StrictInt | None = Field(default=None, gt=0, le=9223372036854775807)
    share_with_store: StrictBool = False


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
        # The approved release snapshots the existing persistent DB before any initialization.
        backup = await run_in_threadpool(prepare_release_database, path)
        if backup is not None:
            LOG.warning("B71_KP_BACKUP %s", json.dumps(backup, sort_keys=True))
        await run_in_threadpool(initialize, path)
        app.state.membership_enabled, seeded_demo = await run_in_threadpool(
            initialize_members, path, settings.membership_enabled, settings.demo_mode)
        if app.state.membership_enabled and not settings.admin_managed:
            raise ValueError('Membership requires CHAT_ADMIN_MANAGED=YES')
        app.state.demo_mode = settings.demo_mode or seeded_demo
        async with httpx.AsyncClient(transport=transport, trust_env=False) as client:
            if settings.mode == "mock":
                endpoint, model, key = "https://chat.example.invalid/chat", "mock", "offline-fixture"
            else:
                endpoint, model, key = settings.endpoint, settings.model, settings.key
            app.state.provider = AsyncProvider(client, endpoint, model, key, settings.deadline, guarded=bool(settings.live_max_calls))
            yield

    app = FastAPI(title="B7-1 AI Chatbot", lifespan=lifespan, docs_url=None, redoc_url=None)
    app.state.membership_enabled = settings.membership_enabled
    app.state.demo_mode = settings.demo_mode

    # Cookie authentication, CSRF, security headers and request correlation share one boundary.
    @app.middleware("http")
    async def record_request(request: Request, call_next):
        request.state.request_id = uuid.uuid4().hex
        start = perf_counter()
        event(request, "request_received", method=request.method)
        status = 500
        try:
            request.state.browser_session = None
            cookie_name, cookie_secure = cookie_options(request)
            cookie = request.cookies.get(cookie_name)
            cookie_error = None
            if cookie and not request.headers.get('authorization') and request.url.path.startswith('/api/'):
                info = await run_in_threadpool(browser_session, path, cookie, settings)
                if info:
                    unsafe = request.method not in {'GET', 'HEAD', 'OPTIONS'}
                    csrf = request.headers.get('x-b71-csrf', '')
                    if unsafe and (not same_origin(request) or not csrf.isascii() or not hmac.compare_digest(csrf, csrf_value(cookie))):
                        cookie_error = error(request, 'CSRF_FORBIDDEN', 403)
                    else:
                        # A background read never renews the idle window. Explicit user
                        # activity is carried separately, bounded by the absolute expiry.
                        if (request.headers.get('x-b71-activity') == '1'
                                and request.url.path.rstrip('/') not in {
                                    '/api/admin/data-search', '/api/admin/data-search/page',
                                    '/api/admin/data-search/editor', '/api/admin/data-search/sql'
                                }):
                            info = await run_in_threadpool(browser_session, path, cookie, settings, touch=True)
                        request.state.browser_session = info
                        request.scope['headers'] = [*request.scope['headers'], (b'authorization', ('Bearer '+cookie).encode('ascii'))]
            local_demo = bool(request.client and request.client.host in {'127.0.0.1','::1','testclient'}
                              and (request.url.hostname in {'127.0.0.1','::1','localhost'}
                                   or (request.client.host == 'testclient' and request.url.hostname == 'testserver')))
            if app.state.demo_mode and not local_demo:
                response = error(request, 'DEMO_LOCAL_ONLY', 403)
            elif cookie_error is not None:
                response = cookie_error
            else:
                response = await call_next(request)
            status = response.status_code
            response.headers["X-Request-ID"] = request.state.request_id
            response.headers["Cache-Control"] = "no-store"
            response.headers["X-Content-Type-Options"] = "nosniff"
            response.headers["Content-Security-Policy"] = CSP
            response.headers["Referrer-Policy"] = "no-referrer"
            if request.state.browser_session and response.status_code < 400:
                response.headers['X-B71-Server-Time'] = str(time())
                response.headers['X-B71-Idle-Expires'] = str(request.state.browser_session['idle_expires_at'])
                response.headers['X-B71-Absolute-Expires'] = str(request.state.browser_session['absolute_expires_at'])
            if cookie and (response.status_code == 401 or request.url.path == '/api/auth/logout' and response.status_code == 204):
                response.delete_cookie(cookie_name, path='/', secure=cookie_secure, httponly=True, samesite='lax')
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

    @app.get("/owner.js", include_in_schema=False)
    def owner_script():
        return FileResponse(WEB / "owner.js", media_type="text/javascript")

    @app.get("/owner.css", include_in_schema=False)
    def owner_style():
        return FileResponse(WEB / "owner.css", media_type="text/css")

    @app.get("/system-admin.js", include_in_schema=False)
    def system_admin_script():
        return FileResponse(WEB / "system-admin.js", media_type="text/javascript")

    @app.get("/system-admin.css", include_in_schema=False)
    def system_admin_style():
        return FileResponse(WEB / "system-admin.css", media_type="text/css")

    @app.get("/business.js", include_in_schema=False)
    def business_script():
        return FileResponse(WEB / "business.js", media_type="text/javascript")

    @app.get("/business.css", include_in_schema=False)
    def business_style():
        return FileResponse(WEB / "business.css", media_type="text/css")

    @app.get("/healthz")
    def health():
        return {"status": "ok"}

    @app.get('/members.js', include_in_schema=False)
    def members_script():
        return FileResponse(WEB / 'members.js', media_type='text/javascript')

    @app.get('/members.css', include_in_schema=False)
    def members_style():
        return FileResponse(WEB / 'members.css', media_type='text/css')

    @app.get('/api-catalog.js', include_in_schema=False)
    def api_catalog_script():
        return FileResponse(WEB / 'api-catalog.js', media_type='text/javascript')

    @app.get('/api-catalog.css', include_in_schema=False)
    def api_catalog_style():
        return FileResponse(WEB / 'api-catalog.css', media_type='text/css')

    @app.get('/workspace.js', include_in_schema=False)
    def workspace_script():
        return FileResponse(WEB / 'workspace.js', media_type='text/javascript')

    @app.get('/workspace.css', include_in_schema=False)
    def workspace_style():
        return FileResponse(WEB / 'workspace.css', media_type='text/css')

    @app.get("/readyz")
    def ready():
        with connect(path) as db:
            repo.check_readiness(db)
        return {"status": "ready"}

    @app.post("/api/auth/register", status_code=201)
    def register(body: Signup, request: Request):
        try:
            with connect(path) as db:
                if app.state.membership_enabled:
                    return apply_signup(db, body)
                uid = Auth(db).register(body.name, body.password)
        except ValueError:
            return error(request, "INVALID_INPUT", 422)
        except sqlite3.IntegrityError as exc:
            if exc.sqlite_errorcode != sqlite3.SQLITE_CONSTRAINT_UNIQUE:
                raise
            return error(request, "REGISTRATION_CONFLICT", 409)
        return {"user_id": uid}

    @app.post("/api/auth/login")
    def login(body: Credentials, request: Request):
        if request.headers.get('x-b71-session') == 'cookie':
            if not same_origin(request):
                return error(request, 'CSRF_FORBIDDEN', 403)
            with connect(path) as db:
                token = login_browser(db, body, settings)
            response = JSONResponse(browser_session(path, token, settings))
            name, secure = cookie_options(request)
            response.set_cookie(name, token, max_age=settings.browser_absolute_seconds,
                                path='/', secure=secure, httponly=True, samesite='lax')
            return response
        with connect(path) as db:
            token = Auth(db, ttl=settings.session_seconds).login(body.name, body.password)
        return {"access_token": token, "token_type": "bearer"}

    @app.get('/api/auth/session', summary='로그인 유지 상태 확인')
    def session_status(request: Request, authorization: str | None = Header(default=None)):
        with connect(path) as db:
            Auth(db).require_user(session_token(authorization), allow_pending=True)
            if request.state.browser_session:
                return request.state.browser_session
            expires = repo.session_expiry(db, Auth._token_hash(session_token(authorization)))
            return {'authenticated': True, 'token_type': 'bearer', 'idle_expires_at': expires,
                    'absolute_expires_at': expires, 'csrf_token': None}

    @app.post('/api/auth/session', summary='사용자 활동으로 로그인 유지 갱신')
    def renew_session(request: Request, authorization: str | None = Header(default=None)):
        with connect(path) as db:
            Auth(db).require_user(session_token(authorization), allow_pending=True)
        if not request.state.browser_session:
            return error(request, 'BROWSER_SESSION_REQUIRED', 403)
        return request.state.browser_session

    @app.post("/api/auth/logout", status_code=204)
    def logout(authorization: str | None = Header(default=None)):
        with connect(path) as db:
            Auth(db).logout(session_token(authorization))

    @app.get("/api/me")
    def profile(authorization: str | None = Header(default=None)):
        with connect(path) as db:
            uid = Auth(db).require_user(session_token(authorization), allow_pending=True)
            name = repo.user_name(db, uid)
            owner = settings.admin_managed and is_admin(db, uid)
            claimed = repo.admin_claimed(db)
            shop = shop_for_owner(db, uid) if settings.admin_managed and not owner else None
            role = "system_admin" if owner else "store_owner" if shop else "customer"
            result = {"user_id": uid, "name": name, "is_admin": owner,
                    "role": role, "store_id": shop[0] if shop else None,
                    "ai_mode": settings.mode, "live_allowed": ai_allowed(db, uid, settings),
                    "setup_available": settings.admin_managed and bool(settings.admin_setup_token) and not claimed}
            if settings.fallback_enabled:
                result["ai_fallback_enabled"] = True
            if app.state.membership_enabled:
                member = account(db, uid)
                result.update(role=member['role'], membership_status=member['status'],
                              store_id=member['store_id'], display_name=member['display_name'],
                              membership_enabled=True, setup_available=False)
            return result

    @app.post("/api/admin/claim")
    def claim(body: AdminClaim, request: Request, authorization: str | None = Header(default=None)):
        if app.state.membership_enabled:
            return error(request, 'MEMBER_BOOTSTRAP_REQUIRED', 403)
        with connect(path) as db:
            uid = Auth(db).require_user(session_token(authorization))
            if (not settings.admin_managed or not settings.admin_setup_token
                    or not hmac.compare_digest(body.setup_token.encode(), settings.admin_setup_token.encode())):
                return error(request, "ADMIN_FORBIDDEN", 403)
            db.execute("BEGIN IMMEDIATE")
            if repo.admin_claimed(db):
                return error(request, "ADMIN_ALREADY_CLAIMED", 409)
            repo.claim_admin(db, uid)
            event(request, "admin_claimed", user_id=uid)
            return {"is_admin": True}

    @app.get("/api/admin/users")
    def admin_users(request: Request, after: int = Query(default=0, ge=0, le=9223372036854775807),
                    authorization: str | None = Header(default=None)):
        with connect(path) as db:
            uid = Auth(db).require_user(session_token(authorization))
            if not settings.admin_managed or not is_admin(db, uid):
                return error(request, "ADMIN_FORBIDDEN", 403)
            rows = repo.admin_users(db, uid, after)
            used = repo.live_attempt_count(db)
            if app.state.membership_enabled:
                rows = [(i,n,a,account(db,i)['role']) for i,n,a,_role in rows]
            cap = effective_cap(db, settings.live_max_calls)
            return {"users": [{"user_id": i, "name": n, "live_allowed": bool(a), "role": role} for i,n,a,role in rows[:100]],
                    "next_after": rows[99][0] if len(rows)>100 else None, "mode":settings.mode,
                    "hard_cap": settings.live_max_calls, "cap":cap, "used":used}

    @app.post("/api/admin/users/{target}/approval")
    def approval(body: Approval, request: Request, target: int = ApiPath(gt=0, le=9223372036854775807),
                 authorization: str | None = Header(default=None)):
        with connect(path) as db:
            uid = Auth(db).require_user(session_token(authorization))
            if not settings.admin_managed or not is_admin(db, uid):
                return error(request, "ADMIN_FORBIDDEN", 403)
            db.execute("BEGIN IMMEDIATE")
            if not repo.user_exists(db, target):
                return error(request, "USER_NOT_FOUND", 404)
            repo.set_ai_access(db, target, body.allowed)
            event(request, "ai_approval_changed", user_id=uid, target_id=target, allowed=body.allowed)
            return {"user_id":target, "live_allowed":body.allowed}

    @app.post("/api/admin/limit")
    def admin_limit(body: Limit, request: Request, authorization: str | None = Header(default=None)):
        with connect(path) as db:
            uid = Auth(db).require_user(session_token(authorization))
            if not settings.admin_managed or not is_admin(db, uid):
                return error(request, "ADMIN_FORBIDDEN", 403)
            if body.cap > settings.live_max_calls:
                return error(request, "ADMIN_CAP_EXCEEDED", 422)
            db.execute("BEGIN IMMEDIATE")
            repo.set_ai_cap(db, body.cap)
            event(request, "ai_cap_changed", user_id=uid, cap=body.cap)
            return {"cap":body.cap}

    # Every history query is scoped to the authenticated user and selected store.
    @app.get("/api/me/chats")
    def history(request: Request, store_id: int | None = None, authorization: str | None = Header(default=None)):
        with connect(path) as db:
            uid = Auth(db).require_user(session_token(authorization))
            if store_id is not None and (not 0 < store_id <= 9223372036854775807 or not store_exists(db, store_id)):
                return error(request, 'STORE_NOT_FOUND', 404)
            if store_id is not None:
                ensure_store_access(db, uid, store_id)
            return [chat_record(row) for row in ChatStore(db).list_for_user(uid, store_id=store_id)]

    def authenticate(token: str) -> int:
        """Verify the caller before beginning a chat; the connection closes before AI I/O."""
        with connect(path) as db:
            return Auth(db).require_user(token)

    def can_use_live(uid: int) -> bool:
        with connect(path) as db:
            return ai_allowed(db, uid, settings)

    def load_chat(uid: int, submission_id: str | None, sid: int | None):
        """Read an existing submission or recent authorized context in one snapshot."""
        with connect(path) as db:
            db.execute("BEGIN")
            if sid is not None:
                ensure_store_access(db, uid, sid)
            store = ChatStore(db)
            context = prompt_context(db, sid) if sid is not None else None
            if sid is not None and context is None:
                return None, [], None, None, False
            saved = store.find_submission(uid, submission_id) if submission_id is not None else None
            if saved is not None:
                return saved, [], context, store.scope_for_chat(saved[0]), True
            return None, store.list_for_user(uid, recent=3, store_id=sid), context, None, True

    def save_chat(token: str, uid: int, question: str, answer: str,
                  submission_id: str | None, sid: int | None):
        """Recheck permissions after AI I/O and commit chat, sharing and submission together."""
        with connect(path) as db:
            db.execute("BEGIN IMMEDIATE")
            if Auth(db).require_user(token) != uid:
                raise PermissionError("authentication required")
            if sid is not None:
                ensure_store_access(db, uid, sid)
            return ChatStore(db).save(uid, question, answer, submission_id, store_id=sid)

    @app.post("/api/chat")
    async def chat(body: Question, request: Request, authorization: str | None = Header(default=None)):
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

        submission_id = str(body.submission_id) if body.submission_id is not None else None
        # This lock is scoped to the configured single server process, not a distributed lock.
        active_users.add(uid)
        try:
            saved, rows, context, saved_scope, exists = await run_in_threadpool(load_chat, uid, submission_id, body.store_id)
            if not exists:
                return error(request, 'STORE_NOT_FOUND', 404)
            if saved is not None:
                if saved[2] != question or saved_scope != body.store_id:
                    return error(request, "SUBMISSION_CONFLICT", 409)
                event(request, "chat_replayed", user_id=uid, chat_id=saved[0])
                result = {"answer": saved[3], "chat_id": saved[0], "chat": chat_record(saved),
                          "request_id": request.state.request_id}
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
                if not settings.admin_managed and uid not in settings.live_user_ids:
                    return error(request, "AI_LIVE_NOT_ALLOWED", 403)
                if fallback_reason:
                    if not await run_in_threadpool(can_use_live, uid):
                        return error(request, "AI_LIVE_NOT_ALLOWED", 403)
                else:
                    reserved = await run_in_threadpool(reserve_live_call, path, uid, settings.live_max_calls, settings.admin_managed)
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
                    answer = await app.state.provider(question, rows, context=context)
                except ProviderError as exc:
                    event(request, "ai_call_failure", logging.WARNING, user_id=uid, code=exc.code,
                          elapsed_ms=round((perf_counter() - start) * 1000, 3))
                    if (settings.fallback_enabled and settings.mode == "live"
                            and exc.code in {"AI_TIMEOUT", "AI_RATE_LIMIT", "AI_UNAVAILABLE"}):
                        fallback_reason = exc.code
                    else:
                        headers = {"Retry-After": str(exc.retry_after)} if exc.retry_after is not None else None
                        return error(request, exc.code, PROVIDER_STATUS[exc.code], headers)
                else:
                    event(request, "ai_call_success", user_id=uid,
                          elapsed_ms=round((perf_counter() - start) * 1000, 3))
            if fallback_reason is not None:
                response_source = "automatic"
                answer = automatic_response(question, context)
                event(request, "automatic_response", user_id=uid, code=fallback_reason)
            if settings.fallback_enabled:
                # The server adds the label before saving, so refresh and replay
                # retain the original label without rewriting historical rows or
                # introducing a database schema migration.
                answer = RESPONSE_LABELS[response_source] + "\n" + answer

            try:
                row = await run_in_threadpool(save_chat, token, uid, question, answer, submission_id, body.store_id)
            except sqlite3.Error:
                event(request, "db_save_failure", logging.WARNING, user_id=uid)
                return error(request, "DB_UNAVAILABLE", 503)
            event(request, "db_save_success", user_id=uid, chat_id=row[0])
            result = {"answer": answer, "chat_id": row[0], "chat": chat_record(row),
                      "request_id": request.state.request_id}
            if settings.fallback_enabled:
                result["response_source"] = response_source
            return result
        finally:
            active_users.remove(uid)

    register_shop_routes(app, path, settings, session_token, error, event)
    register_admin_overview(app, path, settings, session_token, error)
    register_admin_search(app, path, settings, session_token, error)
    register_admin_sql(app, path, settings, session_token, error)
    register_membership_routes(app, path, settings, session_token, error)
    register_business_routes(app, path, settings, session_token, error, event)
    register_api_catalog(app, path, settings, session_token, error)
    return app
