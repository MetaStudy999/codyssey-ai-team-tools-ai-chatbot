"""FastAPI 진입점: 앱 초기화, 공통 인증 경계, 로그인·AI 상담 API 등록."""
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
from .browser_sessions import browser_session, cookie_options, csrf_value, login_browser, same_origin
from .business import register_business_routes, prompt_context, store_exists
from .admin_overview import register_admin_overview
from .api_catalog import register_api_catalog
from .provider import AsyncProvider, ProviderError, mock_response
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
    """Bearer 로그인 토큰을 추출한다. 브라우저 쿠키 인증도 같은 경계를 사용한다."""
    scheme, _, token = (authorization or "").partition(" ")
    return token if scheme.lower() == "bearer" else ""


def event(request, name, level=logging.INFO, **fields):
    """요청 추적 정보만 기록한다. 질문·답변·비밀번호는 로그로 보내지 않는다."""
    LOG.log(level, json.dumps({
        "time": datetime.now(timezone.utc).isoformat(timespec="milliseconds"),
        "request_id": request.state.request_id,
        "event": name,
        **fields,
    }))


def error(request, code, status, headers=None):
    """공통 오류 응답을 만들고 요청 추적 ID를 포함한다."""
    return JSONResponse(
        {"detail": code, "request_id": request.state.request_id},
        status_code=status,
        headers=headers,
    )


def create_app(settings: Settings | None = None, *, transport: httpx.AsyncBaseTransport | None = None):
    """설정과 테스트용 전송을 받아 웹 앱을 구성한다. 운영/모의 AI 경계를 바꾸지 않는다."""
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
        """시작 시 기존 DB 백업 후 초기화하고, 앱 종료 시 AI 통신 자원을 정리한다."""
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
        # 쿠키 인증, 요청 위조 방지, 활동 만료 갱신, 보안 헤더와 요청 로그를 한 경계에서 처리한다.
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
                        if request.headers.get('x-b71-activity') == '1':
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
        # 잘못된 요청을 공통 입력 오류 형식으로 반환한다.
        event(request, "input_invalid")
        return error(request, "INVALID_INPUT", 422)

    @app.exception_handler(PermissionError)
    async def unauthorized(request: Request, _exc):
        # 로그인되지 않았거나 인증이 만료된 요청을 거부한다.
        event(request, "auth_failure")
        return error(request, "AUTH_REQUIRED", 401, {"WWW-Authenticate": "Bearer"})

    @app.exception_handler(sqlite3.Error)
    async def db_error(request: Request, _exc):
        # DB 예외를 안전한 서비스 오류로 전달한다.
        event(request, "db_failure", logging.WARNING)
        return error(request, "DB_UNAVAILABLE", 503)

    @app.get("/")
    def index():
        # 사용자 화면의 HTML을 전달한다.
        return FileResponse(WEB / "chat.html", media_type="text/html")

    @app.get("/chat.js", include_in_schema=False)
    def script():
        # 고객 화면 자바스크립트를 전달한다.
        return FileResponse(WEB / "chat.js", media_type="text/javascript")

    @app.get("/chat.css", include_in_schema=False)
    def style():
        # 고객 화면 스타일 파일을 전달한다.
        return FileResponse(WEB / "chat.css", media_type="text/css")

    @app.get("/owner.js", include_in_schema=False)
    def owner_script():
        # 점주 화면 자바스크립트를 전달한다.
        return FileResponse(WEB / "owner.js", media_type="text/javascript")

    @app.get("/owner.css", include_in_schema=False)
    def owner_style():
        # 점주 화면 스타일 파일을 전달한다.
        return FileResponse(WEB / "owner.css", media_type="text/css")

    @app.get("/system-admin.js", include_in_schema=False)
    def system_admin_script():
        # 관리자 화면 자바스크립트를 전달한다.
        return FileResponse(WEB / "system-admin.js", media_type="text/javascript")

    @app.get("/system-admin.css", include_in_schema=False)
    def system_admin_style():
        # 관리자 화면 스타일 파일을 전달한다.
        return FileResponse(WEB / "system-admin.css", media_type="text/css")

    @app.get("/business.js", include_in_schema=False)
    def business_script():
        # 매장 상담·예약·주문 화면 자바스크립트를 전달한다.
        return FileResponse(WEB / "business.js", media_type="text/javascript")

    @app.get("/business.css", include_in_schema=False)
    def business_style():
        # 매장 업무 화면 스타일 파일을 전달한다.
        return FileResponse(WEB / "business.css", media_type="text/css")

    @app.get("/healthz")
    def health():
        # 웹 프로세스가 응답하는지 확인한다(DB 조회 없음).
        return {"status": "ok"}

    @app.get('/members.js', include_in_schema=False)
    def members_script():
        # 회원 관리 화면 자바스크립트를 전달한다.
        return FileResponse(WEB / 'members.js', media_type='text/javascript')

    @app.get('/members.css', include_in_schema=False)
    def members_style():
        # 회원 관리 화면 스타일 파일을 전달한다.
        return FileResponse(WEB / 'members.css', media_type='text/css')

    @app.get('/api-catalog.js', include_in_schema=False)
    def api_catalog_script():
        # API 목록 화면 자바스크립트를 전달한다.
        return FileResponse(WEB / 'api-catalog.js', media_type='text/javascript')

    @app.get('/api-catalog.css', include_in_schema=False)
    def api_catalog_style():
        # API 목록 화면 스타일 파일을 전달한다.
        return FileResponse(WEB / 'api-catalog.css', media_type='text/css')

    @app.get('/workspace.js', include_in_schema=False)
    def workspace_script():
        # 공통 작업 화면 자바스크립트를 전달한다.
        return FileResponse(WEB / 'workspace.js', media_type='text/javascript')

    @app.get('/workspace.css', include_in_schema=False)
    def workspace_style():
        # 공통 작업 화면 스타일 파일을 전달한다.
        return FileResponse(WEB / 'workspace.css', media_type='text/css')

    @app.get("/readyz")
    def ready():
        # 실제 DB를 읽을 수 있는지 확인하여 준비 상태를 응답한다.
        with connect(path) as db:
            db.execute("SELECT id FROM users LIMIT 1").fetchone()
        return {"status": "ready"}

    @app.post("/api/auth/register", status_code=201)
    def register(body: Signup, request: Request):
        # 가입 신청 또는 기존 가입 방식으로 계정을 생성한다. 이름 충돌과 입력 오류를 구분한다.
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
        # 쿠키 로그인과 기존 Bearer 토큰 로그인을 구분한다. 쿠키 요청은 같은 출처인지 검사한다.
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
        # 본인 세션의 유효 상태와 만료 시각을 읽는다. 아직 승인 대기 중인 회원도 확인할 수 있다.
        with connect(path) as db:
            Auth(db).require_user(session_token(authorization), allow_pending=True)
            if request.state.browser_session:
                return request.state.browser_session
            expires = db.execute('SELECT expires_at FROM sessions WHERE token_hash=?',
                                 (Auth._token_hash(session_token(authorization)),)).fetchone()[0]
            return {'authenticated': True, 'token_type': 'bearer', 'idle_expires_at': expires,
                    'absolute_expires_at': expires, 'csrf_token': None}

    @app.post('/api/auth/session', summary='사용자 활동으로 로그인 유지 갱신')
    def renew_session(request: Request, authorization: str | None = Header(default=None)):
        # 브라우저 활동으로 갱신된 세션 상태를 반환한다.
        with connect(path) as db:
            Auth(db).require_user(session_token(authorization), allow_pending=True)
        if not request.state.browser_session:
            return error(request, 'BROWSER_SESSION_REQUIRED', 403)
        return request.state.browser_session

    @app.post("/api/auth/logout", status_code=204)
    def logout(authorization: str | None = Header(default=None)):
        # 현재 요청의 로그인 세션만 폐기한다.
        with connect(path) as db:
            Auth(db).logout(session_token(authorization))

    @app.get("/api/me")
    def profile(authorization: str | None = Header(default=None)):
        # 본인 계정, 회원 역할, 매장 소속, AI 사용 허용 여부를 조회한다.
        with connect(path) as db:
            uid = Auth(db).require_user(session_token(authorization), allow_pending=True)
            name = db.execute("SELECT name FROM users WHERE id=?", (uid,)).fetchone()[0]
            owner = settings.admin_managed and is_admin(db, uid)
            claimed = db.execute("SELECT 1 FROM admin_owner").fetchone() is not None
            shop = shop_for_owner(db, uid) if settings.admin_managed and not owner else None
            role = "system_admin" if owner else "store_owner" if shop else "customer"
            result = {"user_id": uid, "name": name, "is_admin": owner,
                    "role": role, "store_id": shop[0] if shop else None,
                    "ai_mode": settings.mode, "live_allowed": ai_allowed(db, uid, settings),
                    "setup_available": settings.admin_managed and bool(settings.admin_setup_token) and not claimed}
            if app.state.membership_enabled:
                member = account(db, uid)
                result.update(role=member['role'], membership_status=member['status'],
                              store_id=member['store_id'], display_name=member['display_name'],
                              membership_enabled=True, setup_available=False)
            return result

    @app.post("/api/admin/claim")
    def claim(body: AdminClaim, request: Request, authorization: str | None = Header(default=None)):
        # 회원 관리 활성화 전의 기존 단일 관리자 등록 경로를 보호한다.
        if app.state.membership_enabled:
            return error(request, 'MEMBER_BOOTSTRAP_REQUIRED', 403)
        with connect(path) as db:
            uid = Auth(db).require_user(session_token(authorization))
            if (not settings.admin_managed or not settings.admin_setup_token
                    or not hmac.compare_digest(body.setup_token.encode(), settings.admin_setup_token.encode())):
                return error(request, "ADMIN_FORBIDDEN", 403)
            db.execute("BEGIN IMMEDIATE")
            if db.execute("SELECT 1 FROM admin_owner").fetchone():
                return error(request, "ADMIN_ALREADY_CLAIMED", 409)
            db.execute("INSERT INTO admin_owner VALUES (1,?)", (uid,))
            event(request, "admin_claimed", user_id=uid)
            return {"is_admin": True}

    @app.get("/api/admin/users")
    def admin_users(request: Request, after: int = Query(default=0, ge=0, le=9223372036854775807),
                    authorization: str | None = Header(default=None)):
        # 관리자에게 사용자·AI 허용 현황을 페이지 단위로 제공한다.
        with connect(path) as db:
            uid = Auth(db).require_user(session_token(authorization))
            if not settings.admin_managed or not is_admin(db, uid):
                return error(request, "ADMIN_FORBIDDEN", 403)
            rows = db.execute(
                "SELECT u.id,u.name,COALESCE(a.allowed,0),"
                "CASE WHEN u.id=? THEN 'system_admin' WHEN s.id IS NOT NULL THEN 'store_owner' ELSE 'customer' END "
                "FROM users u LEFT JOIN ai_access a ON a.user_id=u.id "
                "LEFT JOIN stores s ON s.owner_user_id=u.id WHERE u.id>? ORDER BY u.id LIMIT 101",
                (uid, after),
            ).fetchall()
            used = db.execute("SELECT COUNT(*) FROM live_call_reservations").fetchone()[0]
            if app.state.membership_enabled:
                rows = [(i,n,a,account(db,i)['role']) for i,n,a,_role in rows]
            cap = effective_cap(db, settings.live_max_calls)
            return {"users": [{"user_id": i, "name": n, "live_allowed": bool(a), "role": role} for i,n,a,role in rows[:100]],
                    "next_after": rows[99][0] if len(rows)>100 else None, "mode":settings.mode,
                    "hard_cap": settings.live_max_calls, "cap":cap, "used":used}

    @app.post("/api/admin/users/{target}/approval")
    def approval(body: Approval, request: Request, target: int = ApiPath(gt=0, le=9223372036854775807),
                 authorization: str | None = Header(default=None)):
        # 관리자가 특정 사용자 AI 사용 허용만 변경한다. 회원 승인은 별개이다.
        with connect(path) as db:
            uid = Auth(db).require_user(session_token(authorization))
            if not settings.admin_managed or not is_admin(db, uid):
                return error(request, "ADMIN_FORBIDDEN", 403)
            db.execute("BEGIN IMMEDIATE")
            if not db.execute("SELECT 1 FROM users WHERE id=?", (target,)).fetchone():
                return error(request, "USER_NOT_FOUND", 404)
            db.execute("INSERT INTO ai_access VALUES (?,?) ON CONFLICT(user_id) DO UPDATE SET allowed=excluded.allowed",
                       (target, int(body.allowed)))
            event(request, "ai_approval_changed", user_id=uid, target_id=target, allowed=body.allowed)
            return {"user_id":target, "live_allowed":body.allowed}

    @app.post("/api/admin/limit")
    def admin_limit(body: Limit, request: Request, authorization: str | None = Header(default=None)):
        # 서버 상한을 넘지 않는 범위에서 전체 AI 호출 한도를 저장한다.
        with connect(path) as db:
            uid = Auth(db).require_user(session_token(authorization))
            if not settings.admin_managed or not is_admin(db, uid):
                return error(request, "ADMIN_FORBIDDEN", 403)
            if body.cap > settings.live_max_calls:
                return error(request, "ADMIN_CAP_EXCEEDED", 422)
            db.execute("BEGIN IMMEDIATE")
            db.execute("INSERT INTO ai_admin_limit VALUES (1,?) ON CONFLICT(singleton) DO UPDATE SET cap=excluded.cap", (body.cap,))
            event(request, "ai_cap_changed", user_id=uid, cap=body.cap)
            return {"cap":body.cap}

    # Every history query is scoped to the authenticated user and selected store.
    @app.get("/api/me/chats")
    def history(request: Request, store_id: int | None = None, authorization: str | None = Header(default=None)):
        # 본인과 선택한 매장 범위의 상담 내역만 반환한다.
        with connect(path) as db:
            uid = Auth(db).require_user(session_token(authorization))
            if store_id is not None and (not 0 < store_id <= 9223372036854775807 or not store_exists(db, store_id)):
                return error(request, 'STORE_NOT_FOUND', 404)
            if store_id is not None:
                ensure_store_access(db, uid, store_id)
            return [chat_record(row) for row in ChatStore(db).list_for_user(uid, store_id=store_id)]

    def authenticate(token: str) -> int:
        """AI 호출 전에 요청자를 인증한다. 외부 통신 전에 DB 연결을 닫는다."""
        with connect(path) as db:
            return Auth(db).require_user(token)

    def load_chat(uid: int, submission_id: str | None, sid: int | None):
        """한 읽기 시점에서 완료 제출 또는 허용된 최근 상담 문맥을 읽는다."""
        with connect(path) as db:
            db.execute("BEGIN")
            if sid is not None:
                ensure_store_access(db, uid, sid)
            store = ChatStore(db)
            store_context = prompt_context(db, sid) if sid is not None else None
            if sid is not None and store_context is None:
                return None, [], None, None, False
            saved_chat = store.find_submission(uid, submission_id) if submission_id is not None else None
            if saved_chat is not None:
                return saved_chat, [], store_context, store.scope_for_chat(saved_chat[0]), True
            return None, store.list_for_user(uid, recent=3, store_id=sid), store_context, None, True

    def save_chat(token: str, uid: int, question: str, answer: str,
                  submission_id: str | None, sid: int | None):
        """AI 호출 뒤 권한을 다시 확인하고 상담·공유·제출 연결을 함께 저장한다."""
        with connect(path) as db:
            db.execute("BEGIN IMMEDIATE")
            if Auth(db).require_user(token) != uid:
                raise PermissionError("authentication required")
            if sid is not None:
                ensure_store_access(db, uid, sid)
            return ChatStore(db).save(uid, question, answer, submission_id, store_id=sid)

    @app.post("/api/chat")
    async def chat(body: Question, request: Request, authorization: str | None = Header(default=None)):
        # 인증 → 공유 범위 → 중복 제출 → AI 한도 → 답변 → 권한 재확인 후 저장이라는 순서로 처리한다.
        # 1. 로그인 및 회원 상태를 확인한다.
        token = session_token(authorization)
        user_id = await run_in_threadpool(authenticate, token)
        question = body.question.strip()
        if not question:
            event(request, "input_invalid")
            return error(request, "INVALID_INPUT", 422)
        if body.store_id is not None and not body.share_with_store:
            return error(request, 'STORE_SHARE_REQUIRED', 422)
        if body.store_id is None and body.share_with_store:
            return error(request, 'INVALID_INPUT', 422)
        if user_id in active_users:
            return error(request, "CHAT_IN_PROGRESS", 409)

        submission_id = str(body.submission_id) if body.submission_id is not None else None
        # This lock is scoped to the configured single server process, not a distributed lock.
        active_users.add(user_id)
        try:
            # 2. 매장 공유 범위와 이미 저장된 제출을 확인한다.
            (
                saved_chat, recent_chat_rows, store_context,
                saved_store_id, store_exists_in_scope,
            ) = await run_in_threadpool(load_chat, user_id, submission_id, body.store_id)
            if not store_exists_in_scope:
                return error(request, 'STORE_NOT_FOUND', 404)
            if saved_chat is not None:
                if saved_chat[2] != question or saved_store_id != body.store_id:
                    return error(request, "SUBMISSION_CONFLICT", 409)
                event(request, "chat_replayed", user_id=user_id, chat_id=saved_chat[0])
                return {"answer": saved_chat[3], "chat_id": saved_chat[0], "chat": chat_record(saved_chat),
                        "request_id": request.state.request_id}

            # 3. 실제 AI 호출 전 권한과 호출 한도를 예약한다.
            if settings.live_max_calls:
                if not settings.admin_managed and user_id not in settings.live_user_ids:
                    return error(request, "AI_LIVE_NOT_ALLOWED", 403)
                call_reserved = await run_in_threadpool(reserve_live_call, path, user_id, settings.live_max_calls, settings.admin_managed)
                if call_reserved is None:
                    return error(request, "AI_LIVE_NOT_ALLOWED", 403)
                if not call_reserved:
                    return error(request, "AI_BUDGET_EXHAUSTED", 429)
            # 4. DB 연결을 닫은 상태에서 외부 AI 답변을 기다린다.
            event(request, "ai_call_start", user_id=user_id)
            start = perf_counter()
            try:
                answer = await app.state.provider(question, recent_chat_rows, context=store_context)
            except ProviderError as exc:
                event(request, "ai_call_failure", logging.WARNING, user_id=user_id, code=exc.code,
                      elapsed_ms=round((perf_counter() - start) * 1000, 3))
                headers = {"Retry-After": str(exc.retry_after)} if exc.retry_after is not None else None
                return error(request, exc.code, PROVIDER_STATUS[exc.code], headers)
            event(request, "ai_call_success", user_id=user_id,
                  elapsed_ms=round((perf_counter() - start) * 1000, 3))

            try:
                # 5. 저장 직전 권한을 다시 확인하고 기록을 한 번만 저장한다.
                saved_chat_row = await run_in_threadpool(
                    save_chat, token, user_id, question, answer, submission_id, body.store_id,
                )
            except sqlite3.Error:
                event(request, "db_save_failure", logging.WARNING, user_id=user_id)
                return error(request, "DB_UNAVAILABLE", 503)
            event(request, "db_save_success", user_id=user_id, chat_id=saved_chat_row[0])
            return {"answer": answer, "chat_id": saved_chat_row[0], "chat": chat_record(saved_chat_row),
                    "request_id": request.state.request_id}
        finally:
            # 성공·실패 여부와 관계없이 요청 진행 상태를 해제한다.
            active_users.remove(user_id)

    register_shop_routes(app, path, settings, session_token, error, event)
    register_admin_overview(app, path, settings, session_token, error)
    register_membership_routes(app, path, settings, session_token, error)
    register_business_routes(app, path, settings, session_token, error, event)
    register_api_catalog(app, path, settings, session_token, error)
    return app
