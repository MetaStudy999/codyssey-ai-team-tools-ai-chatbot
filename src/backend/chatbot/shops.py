"""Store identity and role boundaries. No live AI or external order actions."""
from typing import Annotated

from fastapi import APIRouter, Header, Query, Request
from pydantic import BaseModel, ConfigDict, Field, StrictInt, StringConstraints

from .auth import Auth
from . import repositories as repo
from .store import connect, is_admin, is_store_owner

Name = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=100)]
Description = Annotated[str, StringConstraints(strip_whitespace=True, max_length=1000)]


class StoreProfile(BaseModel):
    model_config = ConfigDict(extra="forbid")
    name: Name
    description: Description = ""


class StoreCreate(StoreProfile):
    owner_user_id: Annotated[StrictInt, Field(gt=0, le=9223372036854775807)]


def shop_for_owner(db, user_id):
    return repo.shop_for_owner(db, user_id)


def public_store(row):
    return {"store_id": row[0], "name": row[1], "description": row[2]}


def create_shop_router(app, path, settings, session_token, error, event):
    """Create this feature's API router."""
    router = APIRouter()
    def user(db, authorization):
        return Auth(db).require_user(session_token(authorization))

    def admin(db, uid):
        return settings.admin_managed and is_admin(db, uid)

    def owner_store(db, uid):
        if not settings.admin_managed or admin(db, uid) or not is_store_owner(db, uid):
            return None
        return shop_for_owner(db, uid)

    @router.get("/api/admin/stores")
    def list_stores_admin(request: Request,
                          after: Annotated[int, Query(ge=0, le=9223372036854775807)] = 0,
                          authorization: str | None = Header(default=None)):
        with connect(path) as db:
            uid = user(db, authorization)
            if not admin(db, uid):
                return error(request, "ADMIN_FORBIDDEN", 403)
            rows = repo.admin_stores(db, after)
            return {"stores": [{**public_store(r), "owner_user_id": r[3]} for r in rows[:100]],
                    "next_after": rows[99][0] if len(rows) > 100 else None}

    @router.post("/api/admin/stores", status_code=201)
    def create_store(body: StoreCreate, request: Request,
                     authorization: str | None = Header(default=None)):
        with connect(path) as db:
            db.execute("BEGIN IMMEDIATE")
            uid = user(db, authorization)
            if not admin(db, uid):
                return error(request, "ADMIN_FORBIDDEN", 403)
            target = body.owner_user_id
            if not repo.user_exists(db, target):
                return error(request, "USER_NOT_FOUND", 404)
            if is_admin(db, target):
                return error(request, "STORE_OWNER_ROLE_CONFLICT", 409)
            if shop_for_owner(db, target) is not None:
                return error(request, "STORE_OWNER_ALREADY_ASSIGNED", 409)
            if app.state.membership_enabled:
                member = repo.member_role_status(db, target)
                if member != ('store_owner', 'approved'):
                    return error(request, 'MEMBER_APPROVAL_REQUIRED', 409)
            sid = repo.insert_store(db, target, body.name, body.description)
            if app.state.membership_enabled:
                repo.assign_member_store(db, target, sid)
        event(request, "store_created", user_id=uid, store_id=sid, owner_user_id=target)
        return {"store_id": sid, "owner_user_id": target, "name": body.name,
                "description": body.description}

    @router.get("/api/owner/store")
    def get_owner_store(request: Request, authorization: str | None = Header(default=None)):
        with connect(path) as db:
            uid = user(db, authorization)
            row = owner_store(db, uid)
            if row is None:
                return error(request, "OWNER_FORBIDDEN", 403)
            return public_store(row)

    @router.put("/api/owner/store")
    def update_owner_store(body: StoreProfile, request: Request,
                           authorization: str | None = Header(default=None)):
        with connect(path) as db:
            db.execute("BEGIN IMMEDIATE")
            uid = user(db, authorization)
            row = owner_store(db, uid)
            if row is None:
                return error(request, "OWNER_FORBIDDEN", 403)
            sid = row[0]
            repo.update_owner_store(db, sid, uid, body.name, body.description)
        event(request, "store_profile_updated", user_id=uid, store_id=sid)
        return {"store_id": sid, "name": body.name, "description": body.description}

    @router.get("/api/stores")
    def list_public_stores(after: Annotated[int, Query(ge=0, le=9223372036854775807)] = 0,
                           authorization: str | None = Header(default=None)):
        with connect(path) as db:
            uid = user(db, authorization)
            member = repo.member_store_scope(db, uid)
            if member and member[0] == 'customer' and not member[2]:
                rows = repo.public_store_for_member(db, after, member[1])
            else:
                rows = repo.public_stores(db, after)
            return {"stores": [public_store(r) for r in rows[:100]],
                    "next_after": rows[99][0] if len(rows) > 100 else None}

    return router
