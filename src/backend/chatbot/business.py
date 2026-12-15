"""Tenant-scoped public catalog and internal request workflow (no external payments)."""
# 매장 공개 카탈로그, 내부 예약·주문 신청 및 상태 전환. 외부 결제는 하지 않는다.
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
        # 카탈로그 한 개 안에서 상품 식별자가 중복되지 않도록 검증한다.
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
    """DB 기록에 사용할 UTC(협정 세계시) 문자열을 만든다."""
    return datetime.now(timezone.utc).isoformat()


def get_catalog(db, sid):
    """카탈로그 개정 번호와 구조화된 내용을 조회한다. 최초 등록 전에는 기본값을 반환한다."""
    row = db.execute("SELECT revision,content FROM store_catalogs WHERE store_id=?", (sid,)).fetchone()
    return (row[0], Catalog.model_validate_json(row[1])) if row else (0, Catalog())


def store_exists(db, sid):
    """요청 대상 매장이 실제 존재하는지 확인한다."""
    return db.execute("SELECT 1 FROM stores WHERE id=?", (sid,)).fetchone() is not None


def public_catalog(db, sid):
    """매장의 공개 정보와 판매 가능한 메뉴만 반환한다."""
    row = db.execute("SELECT name,description FROM stores WHERE id=?", (sid,)).fetchone()
    if row is None:
        return None
    revision, catalog = get_catalog(db, sid)
    data = catalog.model_dump()
    data["menu"] = [m for m in data["menu"] if m["available"]]
    return {"store_id": sid, "name": row[0], "description": row[1], "revision": revision, **data}


def prompt_context(db, sid):
    """공개 매장 사실만 크기 제한 내에 구성한다. 사용자 자료를 업무 명령으로 사용하지 않는다."""
    data = public_catalog(db, sid)
    if data is None:
        return None
    # Keep the fixed context small enough for the existing provider request cap.
    result = {"name": data["name"], "tone": data["tone"], "menu": [], "faq": []}
    def fits(value):
        """AI에 전달할 공개 매장 정보가 바이트 한도 이내인지 확인한다."""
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
    """같은 상태 재생 또는 정의된 점주 상태 전환만 허용한다."""
    return current_state == requested_state or requested_state in OWNER_REQUEST_TRANSITIONS.get(current_state, ())


REQUEST_COLUMNS = "id,store_id,kind,state,snapshot,created_at,updated_at"


def request_record(row):
    """예약·주문 저장 행을 기존 API 응답의 필드 이름으로 변환한다."""
    return {"id": row[0], "store_id": row[1], "kind": row[2], "state": row[3],
            "details": json.loads(row[4]), "created_at": row[5], "updated_at": row[6]}


def register_business_routes(app, path, settings, session_token, error, event):
    """공개 카탈로그와 고객·점주 요청 처리 API를 등록한다."""
    def user(db, authorization):
        """로그인 토큰과 승인 상태를 검증하여 요청자의 사용자 ID를 반환한다."""
        return Auth(db).require_user(session_token(authorization))

    def owner(db, uid):
        """관리자·미승인 점주를 제외하고 자기 소유 매장만 찾는다."""
        if not settings.admin_managed or is_admin(db, uid) or not is_store_owner(db, uid):
            return None
        return shop_for_owner(db, uid)

    @app.get("/api/stores/{sid}/catalog")
    def catalog_read(sid: RouteId, request: Request, authorization: str | None = Header(default=None)):
        # 인증된 요청자에게 공개 카탈로그를 읽어 반환한다.
        with connect(path) as db:
            db.execute("BEGIN")
            user(db, authorization)
            data = public_catalog(db, sid)
            return data if data is not None else error(request, "STORE_NOT_FOUND", 404)

    @app.get("/api/owner/catalog")
    def owner_catalog(request: Request, authorization: str | None = Header(default=None)):
        # 점주의 자기 매장 카탈로그와 개정 번호를 읽는다.
        with connect(path) as db:
            db.execute("BEGIN")
            row = owner(db, user(db, authorization))
            if row is None:
                return error(request, "OWNER_FORBIDDEN", 403)
            revision, data = get_catalog(db, row[0])
            return {"store_id": row[0], "revision": revision, **data.model_dump()}

    @app.put("/api/owner/catalog")
    def save_catalog(body: CatalogWrite, request: Request, authorization: str | None = Header(default=None)):
        # 자기 매장인지와 개정 번호 충돌을 검사한 뒤 카탈로그를 갱신한다.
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
        # 매장과 요청자 범위를 확인한다. 같은 제출은 재생하고 신규 예약·주문은 당시 정보를 함께 저장한다.
        with connect(path) as db:
            db.execute("BEGIN IMMEDIATE")
            user_id = user(db, authorization)
            if not store_exists(db, sid):
                return error(request, "STORE_NOT_FOUND", 404)
            ensure_store_access(db, user_id, sid)
            # 1. 요청 키와 원본 내용이 일치하면 저장된 응답을 재사용한다.
            request_key = str(body.request_key)
            request_payload_json = json.dumps(body.model_dump(mode="json"), ensure_ascii=False, sort_keys=True)
            existing_request = db.execute("SELECT " + REQUEST_COLUMNS + ",payload FROM store_requests "
                                  "WHERE user_id=? AND request_key=?", (user_id, request_key)).fetchone()
            if existing_request:
                if existing_request[1] != sid or existing_request[7] != request_payload_json:
                    return error(request, "REQUEST_CONFLICT", 409)
                return request_record(existing_request[:7])
            # 2. 예약은 시간 범위, 주문은 메뉴 판매 상태와 가격을 확인한다.
            if isinstance(body, Reservation):
                now = datetime.now(timezone.utc)
                requested_at = body.requested_at.astimezone(timezone.utc)
                if not now < requested_at <= now + timedelta(days=90):
                    return error(request, "RESERVATION_TIME_INVALID", 422)
                snapshot = {"requested_at": requested_at.isoformat(), "guests": body.guests, "note": body.note}
            else:
                _, catalog = get_catalog(db, sid)
                menu_item = next((m for m in catalog.menu if m.id == body.menu_id and m.available), None)
                if menu_item is None:
                    return error(request, "MENU_UNAVAILABLE", 409)
                if menu_item.price != body.expected_price:
                    return error(request, "PRICE_CHANGED", 409)
                snapshot = {"menu_id": menu_item.id, "name": menu_item.name, "unit_price": menu_item.price,
                            "quantity": body.quantity, "total": menu_item.price * body.quantity, "note": body.note}
            # 3. 신청 당시의 예약·가격 정보를 함께 보관한다.
            created_at = utc_now()
            service_request_id = db.execute("INSERT INTO store_requests(store_id,user_id,request_key,kind,state,payload,snapshot,created_at,updated_at) "
                             "VALUES (?,?,?,?,'pending',?,?,?,?)",
                             (sid, user_id, request_key, body.kind, request_payload_json, json.dumps(snapshot, ensure_ascii=False), created_at, created_at)).lastrowid
            result = request_record(db.execute("SELECT " + REQUEST_COLUMNS + " FROM store_requests WHERE id=?", (service_request_id,)).fetchone())
        event(request, "store_request_created", store_id=sid, user_id=user_id, request_kind=body.kind, operation_id=service_request_id)
        return result

    @app.get("/api/me/store-requests")
    def customer_requests(sid: Annotated[int, Query(gt=0, le=9223372036854775807)],
                          authorization: str | None = Header(default=None)):
        # 자기 고객과 해당 매장의 요청만 최신순으로 조회한다.
        with connect(path) as db:
            uid = user(db, authorization)
            rows = db.execute("SELECT " + REQUEST_COLUMNS + " FROM store_requests WHERE user_id=? AND store_id=? ORDER BY id DESC LIMIT 101",
                              (uid, sid)).fetchall()
            return {"requests": [request_record(r) for r in rows[:100]], "truncated": len(rows)>100}

    @app.post("/api/me/store-requests/{rid}/cancel")
    def cancel_request(rid: RouteId, request: Request, authorization: str | None = Header(default=None)):
        # 고객 본인의 대기 요청만 취소한다. 이미 취소한 요청은 기존 결과를 반환한다.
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
        # 점주가 소유한 매장에 들어온 요청만 조회한다.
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
        # 점주 소유 범위와 상태 전환 규칙을 통과한 요청만 변경한다.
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
        # 자기 매장 상담·예약·주문의 한국시간 기준 집계를 읽는다.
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
            requests = dict(db.execute((
                'SELECT kind,COUNT(*) FROM store_requests WHERE store_id=? AND '
                "date(created_at,'+9 hours')=? GROUP BY kind"
            ),
                                       (sid,days[-1])).fetchall())
            recent = db.execute("SELECT c.id,c.created_at,c.question,c.answer FROM store_chat_context sc JOIN chats c ON c.id=sc.chat_id "
                                "WHERE sc.store_id=? ORDER BY c.id DESC LIMIT 100",(sid,)).fetchall()
            return {"store_id":sid,"timezone":"Asia/Seoul","saved_chats_today":counts.get(days[-1],0),
                    "reservations_today":requests.get("reservation",0),"orders_today":requests.get("order",0),
                    "ai_response_rate":None,"daily_saved_chats":[{"date":d,"count":counts.get(d,0)} for d in days],
                    "recent":[{"id":r[0],"created_at":r[1],"question":r[2],"answer":r[3]} for r in recent]}
