"""매장 범위의 공개 정보와 외부 결제 없는 내부 업무를 처리한다."""

import json
from datetime import datetime, timedelta, timezone
from typing import Annotated, Literal
from uuid import UUID

from fastapi import Header, Path as ApiPath, Query, Request
from pydantic import (
    AwareDatetime,
    BaseModel,
    ConfigDict,
    Field,
    StrictBool,
    StrictInt,
    StringConstraints,
    model_validator,
)

from .auth import Auth
from . import repositories as repo
from .store import connect, is_admin, is_store_owner
from .membership import ensure_store_access
from .shops import shop_for_owner

PositiveId = Annotated[StrictInt, Field(gt=0, le=9223372036854775807)]
RouteId = Annotated[int, ApiPath(gt=0, le=9223372036854775807)]
Name = Annotated[
    str, StringConstraints(strip_whitespace=True, min_length=1, max_length=100)
]
Short = Annotated[
    str, StringConstraints(strip_whitespace=True, max_length=200)
]
Long = Annotated[str, StringConstraints(strip_whitespace=True, max_length=500)]
ItemKey = Annotated[str, StringConstraints(pattern=r"^[A-Za-z0-9_-]{1,64}$")]
KST = timezone(timedelta(hours=9))


class StrictModel(BaseModel):
    # 정의하지 않은 입력 필드를 거부하는 기본 모델.
    model_config = ConfigDict(extra="forbid")


class MenuItem(StrictModel):
    # 메뉴 항목과 가격·판매 가능 상태 입력 형식.
    id: ItemKey
    name: Name
    price: Annotated[StrictInt, Field(ge=0, le=10000000)]
    available: StrictBool = True


class FaqItem(StrictModel):
    # 자주 묻는 질문과 답변 입력 형식.
    question: Name
    answer: Annotated[
        str,
        StringConstraints(strip_whitespace=True, min_length=1, max_length=500),
    ]


class Catalog(StrictModel):
    # 매장 공개 정보와 메뉴 및 FAQ 입력 형식.
    hours: Short = ""
    address: Short = ""
    phone: Short = ""
    tone: Literal["friendly", "concise", "formal"] = "friendly"
    menu: list[MenuItem] = Field(default_factory=list, max_length=30)
    faq: list[FaqItem] = Field(default_factory=list, max_length=30)

    @model_validator(mode="after")
    def unique_menu_keys(self):
        """중복 메뉴 식별자가 있으면 입력을 거부한다."""
        if len({item.id for item in self.menu}) != len(self.menu):
            raise ValueError("duplicate menu id")
        return self


class CatalogWrite(Catalog):
    # 수정 충돌 검사에 사용할 버전을 포함한 카탈로그 입력 형식.
    revision: Annotated[StrictInt, Field(ge=0, le=9223372036854775806)]


class Reservation(StrictModel):
    # 내부 예약 요청의 입력 형식.
    kind: Literal["reservation"]
    request_key: UUID
    requested_at: AwareDatetime
    guests: Annotated[StrictInt, Field(ge=1, le=20)]
    note: Long = ""


class Order(StrictModel):
    # 내부 주문 요청의 입력 형식.
    kind: Literal["order"]
    request_key: UUID
    menu_id: ItemKey
    quantity: Annotated[StrictInt, Field(ge=1, le=20)]
    expected_price: Annotated[StrictInt, Field(ge=0, le=10000000)]
    note: Long = ""


RequestBody = Annotated[Reservation | Order, Field(discriminator="kind")]


class Transition(StrictModel):
    # 점주 요청 상태 변경 입력 형식.
    state: Literal["accepted", "rejected", "completed", "cancelled"]


def utc_now():
    """현재 UTC 시각을 ISO 8601 문자열로 반환한다."""
    return datetime.now(timezone.utc).isoformat()


def get_catalog(db, sid):
    """매장 카탈로그의 버전과 검증된 내용을 반환한다."""
    row = repo.catalog_row(db, sid)
    return (
        (row[0], Catalog.model_validate_json(row[1]))
        if row
        else (0, Catalog())
    )


def store_exists(db, sid):
    """지정 매장의 존재 여부를 반환한다."""
    return repo.store_exists(db, sid)


def public_catalog(db, sid):
    """판매 가능한 메뉴만 포함한 매장 공개 정보를 반환한다."""
    row = repo.store_public_row(db, sid)
    if row is None:
        return None
    revision, catalog = get_catalog(db, sid)
    data = catalog.model_dump()
    data["menu"] = [m for m in data["menu"] if m["available"]]
    return {
        "store_id": sid,
        "name": row[0],
        "description": row[1],
        "revision": revision,
        **data,
    }


def prompt_context(db, sid):
    """Only public tenant data; bounded JSON, never privileged instructions."""
    data = public_catalog(db, sid)
    if data is None:
        return None
    # Keep the fixed context small enough for the existing provider request
    # cap.
    result = {
        "name": data["name"],
        "tone": data["tone"],
        "menu": [],
        "faq": [],
    }

    def fits(value):
        """매장 문맥의 직렬화된 크기가 상한 이내인지 확인한다."""
        return (
            len(
                json.dumps(
                    value, ensure_ascii=False, separators=(",", ":")
                ).encode("utf-8")
            )
            <= 1800
        )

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


def can_transition_owner_request(
    current_state: str, requested_state: str
) -> bool:
    """같은 상태 또는 허용 전이만 인정하며 종료된 요청은 재개하지 않는다."""
    return (
        current_state == requested_state
        or requested_state in OWNER_REQUEST_TRANSITIONS.get(current_state, ())
    )


REQUEST_COLUMNS = repo.REQUEST_COLUMNS


def request_record(row):
    """내부 요청 조회 행을 API 응답 사전으로 변환한다."""
    return {
        "id": row[0],
        "store_id": row[1],
        "kind": row[2],
        "state": row[3],
        "details": json.loads(row[4]),
        "created_at": row[5],
        "updated_at": row[6],
    }


def register_business_routes(app, path, settings, session_token, error, event):
    """매장 카탈로그와 내부 예약·주문 관련 경로를 등록한다."""

    def user(db, authorization):
        """세션에서 승인된 사용자 식별자를 얻는다."""
        return Auth(db).require_user(session_token(authorization))

    def owner(db, uid):
        """요청 사용자의 점주 권한과 매장을 확인한다."""
        if (
            not settings.admin_managed
            or is_admin(db, uid)
            or not is_store_owner(db, uid)
        ):
            return None
        return shop_for_owner(db, uid)

    @app.get("/api/stores/{sid}/catalog")
    def catalog_read(
        sid: RouteId,
        request: Request,
        authorization: str | None = Header(default=None),
    ):
        # 인가된 사용자에게 지정 매장의 공개 정보를 반환한다.
        with connect(path) as db:
            db.execute("BEGIN")
            user(db, authorization)
            data = public_catalog(db, sid)
            return (
                data
                if data is not None
                else error(request, "STORE_NOT_FOUND", 404)
            )

    @app.get("/api/owner/catalog")
    def owner_catalog(
        request: Request, authorization: str | None = Header(default=None)
    ):
        # 점주가 관리하는 매장의 카탈로그를 조회한다.
        with connect(path) as db:
            db.execute("BEGIN")
            row = owner(db, user(db, authorization))
            if row is None:
                return error(request, "OWNER_FORBIDDEN", 403)
            revision, data = get_catalog(db, row[0])
            return {
                "store_id": row[0],
                "revision": revision,
                **data.model_dump(),
            }

    @app.put("/api/owner/catalog")
    def save_catalog(
        body: CatalogWrite,
        request: Request,
        authorization: str | None = Header(default=None),
    ):
        # 매장 권한과 버전을 검사하여 카탈로그를 저장한다.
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
            repo.save_catalog(
                db, sid, revision + 1, json.dumps(data, ensure_ascii=False)
            )
        event(request, "store_catalog_updated", user_id=uid, store_id=sid)
        return {"store_id": sid, "revision": revision + 1, **data}

    @app.post("/api/stores/{sid}/requests", status_code=201)
    def create_request(
        sid: RouteId,
        body: RequestBody,
        request: Request,
        authorization: str | None = Header(default=None),
    ):
        # 사용자 권한과 요청 내용을 검증하고 내부 요청을 기록한다.
        with connect(path) as db:
            db.execute("BEGIN IMMEDIATE")
            uid = user(db, authorization)
            if not store_exists(db, sid):
                return error(request, "STORE_NOT_FOUND", 404)
            ensure_store_access(db, uid, sid)
            key = str(body.request_key)
            raw = json.dumps(
                body.model_dump(mode="json"),
                ensure_ascii=False,
                sort_keys=True,
            )
            existing = repo.request_by_key(db, uid, key)
            if existing:
                if existing[1] != sid or existing[7] != raw:
                    return error(request, "REQUEST_CONFLICT", 409)
                return request_record(existing[:7])
            if isinstance(body, Reservation):
                now = datetime.now(timezone.utc)
                when = body.requested_at.astimezone(timezone.utc)
                if not now < when <= now + timedelta(days=90):
                    return error(request, "RESERVATION_TIME_INVALID", 422)
                snapshot = {
                    "requested_at": when.isoformat(),
                    "guests": body.guests,
                    "note": body.note,
                }
            else:
                _, catalog = get_catalog(db, sid)
                item = next(
                    (
                        m
                        for m in catalog.menu
                        if m.id == body.menu_id and m.available
                    ),
                    None,
                )
                if item is None:
                    return error(request, "MENU_UNAVAILABLE", 409)
                if item.price != body.expected_price:
                    return error(request, "PRICE_CHANGED", 409)
                snapshot = {
                    "menu_id": item.id,
                    "name": item.name,
                    "unit_price": item.price,
                    "quantity": body.quantity,
                    "total": item.price * body.quantity,
                    "note": body.note,
                }
            stamp = utc_now()
            rid = repo.insert_request(
                db,
                sid,
                uid,
                key,
                body.kind,
                raw,
                json.dumps(snapshot, ensure_ascii=False),
                stamp,
            )
            result = request_record(repo.request_by_id(db, rid))
        event(
            request,
            "store_request_created",
            store_id=sid,
            user_id=uid,
            request_kind=body.kind,
            operation_id=rid,
        )
        return result

    @app.get("/api/me/store-requests")
    def customer_requests(
        sid: Annotated[int, Query(gt=0, le=9223372036854775807)],
        authorization: str | None = Header(default=None),
    ):
        # 사용자 및 매장 범위의 업무 요청을 조회한다.
        with connect(path) as db:
            uid = user(db, authorization)
            rows = repo.customer_requests(db, uid, sid)
            return {
                "requests": [request_record(r) for r in rows[:100]],
                "truncated": len(rows) > 100,
            }

    @app.post("/api/me/store-requests/{rid}/cancel")
    def cancel_request(
        rid: RouteId,
        request: Request,
        authorization: str | None = Header(default=None),
    ):
        # 본인의 취소 가능한 내부 요청을 취소한다.
        with connect(path) as db:
            db.execute("BEGIN IMMEDIATE")
            uid = user(db, authorization)
            row = repo.customer_request(db, rid, uid)
            if row is None:
                return error(request, "REQUEST_NOT_FOUND", 404)
            if row[3] == "cancelled":
                return request_record(row)
            if row[3] != "pending":
                return error(request, "REQUEST_STATE_CONFLICT", 409)
            repo.cancel_customer_request(db, rid, uid, utc_now())
            result = request_record(repo.request_by_id(db, rid))
        event(
            request, "store_request_cancelled", user_id=uid, operation_id=rid
        )
        return result

    @app.get("/api/owner/requests")
    def owner_requests(
        request: Request, authorization: str | None = Header(default=None)
    ):
        # 점주 매장 범위의 업무 요청을 조회한다.
        with connect(path) as db:
            db.execute("BEGIN")
            row = owner(db, user(db, authorization))
            if row is None:
                return error(request, "OWNER_FORBIDDEN", 403)
            rows = repo.owner_requests(db, row[0])
            return {
                "requests": [request_record(r) for r in rows[:100]],
                "truncated": len(rows) > 100,
            }

    @app.put("/api/owner/requests/{rid}")
    def transition_request(
        rid: RouteId,
        body: Transition,
        request: Request,
        authorization: str | None = Header(default=None),
    ):
        # 점주의 권한과 상태 전이 규칙을 검사하여 요청을 변경한다.
        with connect(path) as db:
            db.execute("BEGIN IMMEDIATE")
            uid = user(db, authorization)
            shop = owner(db, uid)
            if shop is None:
                return error(request, "OWNER_FORBIDDEN", 403)
            row = repo.owner_request(db, rid, shop[0])
            if row is None:
                return error(request, "REQUEST_NOT_FOUND", 404)
            if row[3] == body.state:
                return request_record(row)
            if not can_transition_owner_request(row[3], body.state):
                return error(request, "REQUEST_STATE_CONFLICT", 409)
            repo.transition_owner_request(
                db, rid, shop[0], body.state, utc_now()
            )
            result = request_record(repo.request_by_id(db, rid))
        event(
            request,
            "store_request_transition",
            user_id=uid,
            store_id=shop[0],
            operation_id=rid,
            state=body.state,
        )
        return result

    @app.get("/api/owner/activity")
    def owner_activity(
        request: Request, authorization: str | None = Header(default=None)
    ):
        # 점주 매장의 상담 및 업무 요청 통계를 조회한다.
        with connect(path) as db:
            db.execute("BEGIN")
            shop = owner(db, user(db, authorization))
            if shop is None:
                return error(request, "OWNER_FORBIDDEN", 403)
            sid = shop[0]
            today = datetime.now(KST).date()
            days = [
                (today - timedelta(days=i)).isoformat()
                for i in range(6, -1, -1)
            ]
            counts, requests, recent = repo.owner_activity(db, sid, days)
            return {
                "store_id": sid,
                "timezone": "Asia/Seoul",
                "saved_chats_today": counts.get(days[-1], 0),
                "reservations_today": requests.get("reservation", 0),
                "orders_today": requests.get("order", 0),
                "ai_response_rate": None,
                "daily_saved_chats": [
                    {"date": d, "count": counts.get(d, 0)} for d in days
                ],
                "recent": [
                    {
                        "id": r[0],
                        "created_at": r[1],
                        "question": r[2],
                        "answer": r[3],
                    }
                    for r in recent
                ],
            }
