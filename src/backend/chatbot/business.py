"""Tenant-scoped public catalog and internal request workflow (no external payments)."""
import json
from datetime import datetime, timedelta, timezone
from typing import Annotated, Literal
from uuid import UUID

from fastapi import Header, Path as ApiPath, Query, Request
from pydantic import AwareDatetime, BaseModel, ConfigDict, Field, StrictBool, StrictInt, StringConstraints, model_validator

from .auth import Auth
from .store import connect, is_admin, is_store_owner
from .membership import ensure_store_access
from .shops import shop_for_owner

PositiveId = Annotated[StrictInt, Field(gt=0, le=9223372036854775807)]
RouteId = Annotated[int, ApiPath(gt=0, le=9223372036854775807)]
Name = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=100)]
Short = Annotated[str, StringConstraints(strip_whitespace=True, max_length=200)]
Long = Annotated[str, StringConstraints(strip_whitespace=True, max_length=500)]
ItemKey = Annotated[str, StringConstraints(pattern=r"^[A-Za-z0-9_-]{1,64}$")]
KST = timezone(timedelta(hours=9))


class StrictModel(BaseModel):
    model_config = ConfigDict(extra="forbid")


class MenuItem(StrictModel):
    id: ItemKey
    name: Name
    price: Annotated[StrictInt, Field(ge=0, le=10000000)]
    available: StrictBool = True


class FaqItem(StrictModel):
    question: Name
    answer: Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=500)]


class Catalog(StrictModel):
    hours: Short = ""
    address: Short = ""
    phone: Short = ""
    tone: Literal["friendly", "concise", "formal"] = "friendly"
    menu: list[MenuItem] = Field(default_factory=list, max_length=30)
    faq: list[FaqItem] = Field(default_factory=list, max_length=30)

    @model_validator(mode="after")
    def unique_menu_keys(self):
        if len({item.id for item in self.menu}) != len(self.menu):
            raise ValueError("duplicate menu id")
        return self


class CatalogWrite(Catalog):
    revision: Annotated[StrictInt, Field(ge=0, le=9223372036854775806)]


class Reservation(StrictModel):
    kind: Literal["reservation"]
    request_key: UUID
    requested_at: AwareDatetime
    guests: Annotated[StrictInt, Field(ge=1, le=20)]
    note: Long = ""


class Order(StrictModel):
    kind: Literal["order"]
    request_key: UUID
    menu_id: ItemKey
    quantity: Annotated[StrictInt, Field(ge=1, le=20)]
    expected_price: Annotated[StrictInt, Field(ge=0, le=10000000)]
    note: Long = ""


RequestBody = Annotated[Reservation | Order, Field(discriminator="kind")]


class Transition(StrictModel):
    state: Literal["accepted", "rejected", "completed", "cancelled"]


def utc_now():
    return datetime.now(timezone.utc).isoformat()


def get_catalog(db, sid):
    row = db.execute("SELECT revision,content FROM store_catalogs WHERE store_id=?", (sid,)).fetchone()
    return (row[0], Catalog.model_validate_json(row[1])) if row else (0, Catalog())


def store_exists(db, sid):
    return db.execute("SELECT 1 FROM stores WHERE id=?", (sid,)).fetchone() is not None


def public_catalog(db, sid):
    row = db.execute("SELECT name,description FROM stores WHERE id=?", (sid,)).fetchone()
    if row is None:
        return None
    revision, catalog = get_catalog(db, sid)
    data = catalog.model_dump()
    data["menu"] = [m for m in data["menu"] if m["available"]]
    return {"store_id": sid, "name": row[0], "description": row[1], "revision": revision, **data}


def prompt_context(db, sid):
    """Only public tenant data; bounded JSON, never privileged instructions."""
    data = public_catalog(db, sid)
    if data is None:
        return None
    # Keep the fixed context small enough for the existing provider request cap.
    result = {"name": data["name"], "tone": data["tone"], "menu": [], "faq": []}
    def fits(value):
        return len(json.dumps(value, ensure_ascii=False, separators=(",", ":")).encode("utf-8")) <= 1800
    for key in ("description", "hours", "address", "phone"):
        candidate = {**result, key: data[key]}
        if fits(candidate):
            result = candidate
    # Alternate types so one long menu list cannot crowd out all FAQs.
    for i in range(max(len(data["menu"]), len(data["faq"]))):
        for key in ("menu", "faq"):
            if i >= len(data[key]):
                continue
            candidate = {**result, key: [*result[key], data[key][i]]}
            if fits(candidate):
                result = candidate
    return result


# Owner transitions only; customer cancellation has its own authorization path.
OWNER_REQUEST_TRANSITIONS = {
    "pending": frozenset({"accepted", "rejected"}),
    "accepted": frozenset({"completed", "cancelled"}),
}


def can_transition_owner_request(current_state: str, requested_state: str) -> bool:
    """Allow replay or a defined owner transition; never reopen a terminal request."""
    return current_state == requested_state or requested_state in OWNER_REQUEST_TRANSITIONS.get(current_state, ())


REQUEST_COLUMNS = "id,store_id,kind,state,snapshot,created_at,updated_at"


def request_record(row):
    return {"id": row[0], "store_id": row[1], "kind": row[2], "state": row[3],
            "details": json.loads(row[4]), "created_at": row[5], "updated_at": row[6]}


def register_business_routes(app, path, settings, session_token, error, event):
    def user(db, authorization):
        return Auth(db).require_user(session_token(authorization))

    def owner(db, uid):
        if not settings.admin_managed or is_admin(db, uid) or not is_store_owner(db, uid):
            return None
        return shop_for_owner(db, uid)

    @app.get("/api/stores/{sid}/catalog")
    def catalog_read(sid: RouteId, request: Request, authorization: str | None = Header(default=None)):
        with connect(path) as db:
            db.execute("BEGIN")
            user(db, authorization)
            data = public_catalog(db, sid)
            return data if data is not None else error(request, "STORE_NOT_FOUND", 404)

    @app.get("/api/owner/catalog")
    def owner_catalog(request: Request, authorization: str | None = Header(default=None)):
        with connect(path) as db:
            db.execute("BEGIN")
            row = owner(db, user(db, authorization))
            if row is None:
                return error(request, "OWNER_FORBIDDEN", 403)
            revision, data = get_catalog(db, row[0])
            return {"store_id": row[0], "revision": revision, **data.model_dump()}

    @app.put("/api/owner/catalog")
    def save_catalog(body: CatalogWrite, request: Request, authorization: str | None = Header(default=None)):
        with connect(path) as db:
            db.execute("BEGIN IMMEDIATE")
            uid = user(db, authorization)
            row = owner(db, uid)
            if row is None:
                return error(request, "OWNER_FORBIDDEN", 403)
            sid = row[0]
            revision, _ = get_catalog(db, sid)
            if revision != body.revision:
                return error(request, "CATALOG_CONFLICT", 409)
            data = body.model_dump(exclude={"revision"})
            db.execute("INSERT INTO store_catalogs(store_id,revision,content) VALUES (?,?,?) "
                       "ON CONFLICT(store_id) DO UPDATE SET revision=excluded.revision,content=excluded.content",
                       (sid, revision+1, json.dumps(data, ensure_ascii=False)))
        event(request, "store_catalog_updated", user_id=uid, store_id=sid)
        return {"store_id": sid, "revision": revision+1, **data}

    @app.post("/api/stores/{sid}/requests", status_code=201)
    def create_request(sid: RouteId, body: RequestBody, request: Request,
                       authorization: str | None = Header(default=None)):
        with connect(path) as db:
            db.execute("BEGIN IMMEDIATE")
            uid = user(db, authorization)
            if not store_exists(db, sid):
                return error(request, "STORE_NOT_FOUND", 404)
            ensure_store_access(db, uid, sid)
            key = str(body.request_key)
            raw = json.dumps(body.model_dump(mode="json"), ensure_ascii=False, sort_keys=True)
            existing = db.execute("SELECT " + REQUEST_COLUMNS + ",payload FROM store_requests "
                                  "WHERE user_id=? AND request_key=?", (uid, key)).fetchone()
            if existing:
                if existing[1] != sid or existing[7] != raw:
                    return error(request, "REQUEST_CONFLICT", 409)
                return request_record(existing[:7])
            if isinstance(body, Reservation):
                now = datetime.now(timezone.utc)
                when = body.requested_at.astimezone(timezone.utc)
                if not now < when <= now + timedelta(days=90):
                    return error(request, "RESERVATION_TIME_INVALID", 422)
                snapshot = {"requested_at": when.isoformat(), "guests": body.guests, "note": body.note}
            else:
                _, catalog = get_catalog(db, sid)
                item = next((m for m in catalog.menu if m.id == body.menu_id and m.available), None)
                if item is None:
                    return error(request, "MENU_UNAVAILABLE", 409)
                if item.price != body.expected_price:
                    return error(request, "PRICE_CHANGED", 409)
                snapshot = {"menu_id": item.id, "name": item.name, "unit_price": item.price,
                            "quantity": body.quantity, "total": item.price*body.quantity, "note": body.note}
            stamp = utc_now()
            rid = db.execute("INSERT INTO store_requests(store_id,user_id,request_key,kind,state,payload,snapshot,created_at,updated_at) "
                             "VALUES (?,?,?,?,'pending',?,?,?,?)",
                             (sid, uid, key, body.kind, raw, json.dumps(snapshot, ensure_ascii=False), stamp, stamp)).lastrowid
            result = request_record(db.execute("SELECT " + REQUEST_COLUMNS + " FROM store_requests WHERE id=?", (rid,)).fetchone())
        event(request, "store_request_created", store_id=sid, user_id=uid, request_kind=body.kind, operation_id=rid)
        return result

    @app.get("/api/me/store-requests")
    def customer_requests(sid: Annotated[int, Query(gt=0, le=9223372036854775807)],
                          authorization: str | None = Header(default=None)):
        with connect(path) as db:
            uid = user(db, authorization)
            rows = db.execute("SELECT " + REQUEST_COLUMNS + " FROM store_requests WHERE user_id=? AND store_id=? ORDER BY id DESC LIMIT 101",
                              (uid, sid)).fetchall()
            return {"requests": [request_record(r) for r in rows[:100]], "truncated": len(rows)>100}

    @app.post("/api/me/store-requests/{rid}/cancel")
    def cancel_request(rid: RouteId, request: Request, authorization: str | None = Header(default=None)):
        with connect(path) as db:
            db.execute("BEGIN IMMEDIATE")
            uid = user(db, authorization)
            row = db.execute("SELECT " + REQUEST_COLUMNS + " FROM store_requests WHERE id=? AND user_id=?", (rid,uid)).fetchone()
            if row is None:
                return error(request, "REQUEST_NOT_FOUND", 404)
            if row[3] == "cancelled":
                return request_record(row)
            if row[3] != "pending":
                return error(request, "REQUEST_STATE_CONFLICT", 409)
            db.execute("UPDATE store_requests SET state='cancelled',updated_at=? WHERE id=? AND user_id=?", (utc_now(),rid,uid))
            result = request_record(db.execute("SELECT " + REQUEST_COLUMNS + " FROM store_requests WHERE id=?", (rid,)).fetchone())
        event(request,"store_request_cancelled",user_id=uid,operation_id=rid)
        return result

    @app.get("/api/owner/requests")
    def owner_requests(request: Request, authorization: str | None = Header(default=None)):
        with connect(path) as db:
            db.execute("BEGIN")
            row = owner(db, user(db, authorization))
            if row is None:
                return error(request, "OWNER_FORBIDDEN", 403)
            rows = db.execute("SELECT " + REQUEST_COLUMNS + " FROM store_requests WHERE store_id=? ORDER BY id DESC LIMIT 101",
                              (row[0],)).fetchall()
            return {"requests":[request_record(r) for r in rows[:100]],"truncated":len(rows)>100}

    @app.put("/api/owner/requests/{rid}")
    def transition_request(rid: RouteId, body: Transition, request: Request,
                           authorization: str | None = Header(default=None)):
        with connect(path) as db:
            db.execute("BEGIN IMMEDIATE")
            uid = user(db, authorization)
            shop = owner(db, uid)
            if shop is None:
                return error(request, "OWNER_FORBIDDEN", 403)
            row = db.execute("SELECT " + REQUEST_COLUMNS + " FROM store_requests WHERE id=? AND store_id=?",
                             (rid,shop[0])).fetchone()
            if row is None:
                return error(request, "REQUEST_NOT_FOUND", 404)
            if row[3] == body.state:
                return request_record(row)
            if not can_transition_owner_request(row[3], body.state):
                return error(request, "REQUEST_STATE_CONFLICT", 409)
            db.execute("UPDATE store_requests SET state=?,updated_at=? WHERE id=? AND store_id=?",
                       (body.state,utc_now(),rid,shop[0]))
            result = request_record(db.execute("SELECT " + REQUEST_COLUMNS + " FROM store_requests WHERE id=?", (rid,)).fetchone())
        event(request,"store_request_transition",user_id=uid,store_id=shop[0],operation_id=rid,state=body.state)
        return result

    @app.get("/api/owner/activity")
    def owner_activity(request: Request, authorization: str | None = Header(default=None)):
        with connect(path) as db:
            db.execute("BEGIN")
            shop = owner(db,user(db,authorization))
            if shop is None:
                return error(request,"OWNER_FORBIDDEN",403)
            sid = shop[0]
            today = datetime.now(KST).date()
            days = [(today-timedelta(days=i)).isoformat() for i in range(6,-1,-1)]
            counts = dict(db.execute("SELECT date(c.created_at,'+9 hours'),COUNT(*) FROM store_chat_context sc JOIN chats c ON c.id=sc.chat_id "
                                     "WHERE sc.store_id=? AND date(c.created_at,'+9 hours') BETWEEN ? AND ? GROUP BY 1",
                                     (sid,days[0],days[-1])).fetchall())
            requests = dict(db.execute("SELECT kind,COUNT(*) FROM store_requests WHERE store_id=? AND date(created_at,'+9 hours')=? GROUP BY kind",
                                       (sid,days[-1])).fetchall())
            recent = db.execute("SELECT c.id,c.created_at,c.question,c.answer FROM store_chat_context sc JOIN chats c ON c.id=sc.chat_id "
                                "WHERE sc.store_id=? ORDER BY c.id DESC LIMIT 100",(sid,)).fetchall()
            return {"store_id":sid,"timezone":"Asia/Seoul","saved_chats_today":counts.get(days[-1],0),
                    "reservations_today":requests.get("reservation",0),"orders_today":requests.get("order",0),
                    "ai_response_rate":None,"daily_saved_chats":[{"date":d,"count":counts.get(d,0)} for d in days],
                    "recent":[{"id":r[0],"created_at":r[1],"question":r[2],"answer":r[3]} for r in recent]}
