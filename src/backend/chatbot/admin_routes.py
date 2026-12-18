"""Administrator claim, user approval, and AI limits."""

import hmac

from fastapi import APIRouter, Header, Path as ApiPath, Query, Request

from . import repositories as repo
from .auth import Auth
from .http_support import error, event, session_token
from .membership import account
from .schemas import AdminClaim, Approval, Limit
from .store import connect, effective_cap, is_admin


def create_admin_router(app, path, settings):
    """Create administrator access and AI budget endpoints."""
    router = APIRouter()
    @router.post("/api/admin/claim")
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

    @router.get("/api/admin/users")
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

    @router.post("/api/admin/users/{target}/approval")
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

    @router.post("/api/admin/limit")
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

    return router
