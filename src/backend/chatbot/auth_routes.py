"""회원가입, 로그인, 로그아웃, 세션 및 본인 정보 API를 등록한다."""

import sqlite3

from fastapi import Header, Request
from fastapi.responses import JSONResponse

from . import repositories as repo
from .auth import Auth
from .browser_sessions import (
    browser_session,
    cookie_options,
    login_browser,
    same_origin,
)
from .http_support import error, session_token
from .membership import Signup, account, apply_signup
from .schemas import Credentials
from .shops import shop_for_owner
from .store import ai_allowed, connect, is_admin


def register_auth_routes(app, path, settings):
    """인증과 사용자 프로필 경로를 연결한다."""
    @app.post("/api/auth/register", status_code=201)
    def register(body: Signup, request: Request):
        # 입력 및 설정을 검증하여 회원가입 요청을 처리한다.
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
        # 인증 정보를 검증하고 세션을 발급한다.
        if request.headers.get('x-b71-session') == 'cookie':
            if not same_origin(request):
                return error(request, 'CSRF_FORBIDDEN', 403)
            with connect(path) as db:
                token = login_browser(db, body, settings)
            response = JSONResponse(browser_session(path, token, settings))
            name, secure = cookie_options(request)
            response.set_cookie(
                name,
                token,
                max_age=settings.browser_absolute_seconds,
                path='/',
                secure=secure,
                httponly=True,
                samesite='lax',
            )
            return response
        with connect(path) as db:
            token = Auth(db, ttl=settings.session_seconds).login(
                body.name, body.password
            )
        return {"access_token": token, "token_type": "bearer"}

    @app.get('/api/auth/session', summary='로그인 유지 상태 확인')
    def session_status(
        request: Request, authorization: str | None = Header(default=None)
    ):
        # 현재 브라우저 세션 상태를 조회한다.
        with connect(path) as db:
            Auth(db).require_user(
                session_token(authorization), allow_pending=True
            )
            if request.state.browser_session:
                return request.state.browser_session
            expires = repo.session_expiry(
                db, Auth._token_hash(session_token(authorization))
            )
            return {
                'authenticated': True,
                'token_type': 'bearer',
                'idle_expires_at': expires,
                'absolute_expires_at': expires,
                'csrf_token': None,
            }

    @app.post('/api/auth/session', summary='사용자 활동으로 로그인 유지 갱신')
    def renew_session(
        request: Request, authorization: str | None = Header(default=None)
    ):
        # 명시적 사용자 활동에 따라 세션 유지 상태를 갱신한다.
        with connect(path) as db:
            Auth(db).require_user(
                session_token(authorization), allow_pending=True
            )
        if not request.state.browser_session:
            return error(request, 'BROWSER_SESSION_REQUIRED', 403)
        return request.state.browser_session

    @app.post("/api/auth/logout", status_code=204)
    def logout(authorization: str | None = Header(default=None)):
        # 요청 세션을 폐기한다.
        with connect(path) as db:
            Auth(db).logout(session_token(authorization))

    @app.get("/api/me")
    def profile(authorization: str | None = Header(default=None)):
        # 현재 사용자의 프로필과 역할 정보를 반환한다.
        with connect(path) as db:
            uid = Auth(db).require_user(
                session_token(authorization), allow_pending=True
            )
            name = repo.user_name(db, uid)
            owner = settings.admin_managed and is_admin(db, uid)
            claimed = repo.admin_claimed(db)
            shop = (
                shop_for_owner(db, uid)
                if settings.admin_managed and not owner
                else None
            )
            role = (
                "system_admin"
                if owner
                else "store_owner" if shop else "customer"
            )
            result = {
                "user_id": uid,
                "name": name,
                "is_admin": owner,
                "role": role,
                "store_id": shop[0] if shop else None,
                "ai_mode": settings.mode,
                "live_allowed": ai_allowed(db, uid, settings),
                "setup_available": (
                    settings.admin_managed
                    and bool(settings.admin_setup_token)
                    and not claimed
                ),
            }
            if settings.fallback_enabled:
                result["ai_fallback_enabled"] = True
            if app.state.membership_enabled:
                member = account(db, uid)
                result.update(
                    role=member['role'],
                    membership_status=member['status'],
                    store_id=member['store_id'],
                    display_name=member['display_name'],
                    membership_enabled=True,
                    setup_available=False,
                )
            return result
