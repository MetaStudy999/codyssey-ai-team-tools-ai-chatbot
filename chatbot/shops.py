"""Store identity and role boundaries. No live AI or external order actions."""
from typing import Annotated

from fastapi import Header, Query, Request
from pydantic import BaseModel, ConfigDict, Field, StrictInt, StringConstraints

from .auth import Auth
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
    return db.execute(
        "SELECT id,name,description FROM stores WHERE owner_user_id=?", (user_id,)
    ).fetchone()


def public_store(row):
    return {"store_id": row[0], "name": row[1], "description": row[2]}


def register_shop_routes(app, path, settings, session_token, error, event):
    def user(db, authorization):
        return Auth(db).require_user(session_token(authorization))

    def admin(db, uid):
        return settings.admin_managed and is_admin(db, uid)

    def owner_store(db, uid):
        if not settings.admin_managed or admin(db, uid) or not is_store_owner(db, uid):
            return None
        return shop_for_owner(db, uid)

    @app.get("/api/admin/stores")
    def list_stores_admin(request: Request,
                          after: Annotated[int, Query(ge=0, le=9223372036854775807)] = 0,
                          authorization: str | None = Header(default=None)):
        with connect(path) as db:
            uid = user(db, authorization)
            if not admin(db, uid):
                return error(request, "ADMIN_FORBIDDEN", 403)
            rows = db.execute(
                "SELECT id,name,description,owner_user_id FROM stores "
                "WHERE id>? ORDER BY id LIMIT 101", (after,)
            ).fetchall()
            return {"stores": [{**public_store(r), "owner_user_id": r[3]} for r in rows[:100]],
                    "next_after": rows[99][0] if len(rows) > 100 else None}

    @app.post("/api/admin/stores", status_code=201)
    def create_store(body: StoreCreate, request: Request,
                     authorization: str | None = Header(default=None)):
        with connect(path) as db:
            db.execute("BEGIN IMMEDIATE")
            uid = user(db, authorization)
            if not admin(db, uid):
                return error(request, "ADMIN_FORBIDDEN", 403)
            target = body.owner_user_id
            if db.execute("SELECT 1 FROM users WHERE id=?", (target,)).fetchone() is None:
                return error(request, "USER_NOT_FOUND", 404)
            if is_admin(db, target):
                return error(request, "STORE_OWNER_ROLE_CONFLICT", 409)
            if shop_for_owner(db, target) is not None:
                return error(request, "STORE_OWNER_ALREADY_ASSIGNED", 409)
            if app.state.membership_enabled:
                member = db.execute('SELECT role,status FROM member_accounts WHERE user_id=?', (target,)).fetchone()
                if member != ('store_owner', 'approved'):
                    return error(request, 'MEMBER_APPROVAL_REQUIRED', 409)
            sid = db.execute(
                "INSERT INTO stores(owner_user_id,name,description) VALUES (?,?,?)",
                (target, body.name, body.description),
            ).lastrowid
            if app.state.membership_enabled:
                db.execute('UPDATE member_accounts SET store_id=?,revision=revision+1 WHERE user_id=?', (sid, target))
        event(request, "store_created", user_id=uid, store_id=sid, owner_user_id=target)
        return {"store_id": sid, "owner_user_id": target, "name": body.name,
                "description": body.description}

    @app.get("/api/owner/store")
    def get_owner_store(request: Request, authorization: str | None = Header(default=None)):
        with connect(path) as db:
            uid = user(db, authorization)
            row = owner_store(db, uid)
            if row is None:
                return error(request, "OWNER_FORBIDDEN", 403)
            return public_store(row)

    @app.put("/api/owner/store")
    def update_owner_store(body: StoreProfile, request: Request,
                           authorization: str | None = Header(default=None)):
        with connect(path) as db:
            db.execute("BEGIN IMMEDIATE")
            uid = user(db, authorization)
            row = owner_store(db, uid)
            if row is None:
                return error(request, "OWNER_FORBIDDEN", 403)
            sid = row[0]
            db.execute("UPDATE stores SET name=?,description=? WHERE id=? AND owner_user_id=?",
                       (body.name, body.description, sid, uid))
        event(request, "store_profile_updated", user_id=uid, store_id=sid)
        return {"store_id": sid, "name": body.name, "description": body.description}

    @app.get("/api/stores")
    def list_public_stores(after: Annotated[int, Query(ge=0, le=9223372036854775807)] = 0,
                           authorization: str | None = Header(default=None)):
        with connect(path) as db:
            uid = user(db, authorization)
            member = db.execute('SELECT role,store_id,legacy FROM member_accounts WHERE user_id=?', (uid,)).fetchone()
            if member and member[0] == 'customer' and not member[2]:
                rows = db.execute('SELECT id,name,description FROM stores WHERE id>? AND id=?', (after, member[1])).fetchall()
            else:
                rows = db.execute("SELECT id,name,description FROM stores WHERE id>? ORDER BY id LIMIT 101",
                                  (after,)).fetchall()
            return {"stores": [public_store(r) for r in rows[:100]],
                    "next_after": rows[99][0] if len(rows) > 100 else None}
