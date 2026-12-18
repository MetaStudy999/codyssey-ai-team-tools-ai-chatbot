"""Administrator-only operational SQLite search using fixed, bounded SELECTs."""

from contextlib import closing
from dataclasses import dataclass
from html import escape
import sqlite3
from time import monotonic

from fastapi import Header, Query, Request
from fastapi.responses import HTMLResponse, Response

from .auth import Auth
from .store import is_admin


@dataclass(frozen=True)
class Preset:
    """One approved query and its labels; never accepts client SQL."""

    title: str
    description: str
    sql: str
    aggregate: bool = False


PRESETS = {
    "members_pending": Preset(
        "승인 대기 회원", "승인 요청 번호, 회원 번호, 역할, 상태, 신청 일시",
        """SELECT id AS request_id, user_id, requested_role, store_id,
                  state, created_at FROM member_requests
           WHERE state = 'pending' ORDER BY created_at DESC, id DESC LIMIT 100""",
    ),
    "members_by_role": Preset(
        "역할별 회원 수", "회원 역할 및 가입 상태별 인원",
        """SELECT role, status, COUNT(*) AS member_count FROM member_accounts
           GROUP BY role, status ORDER BY role, status LIMIT 100""", True,
    ),
    "active_sessions": Preset(
        "유효 로그인 세션", "인증 토큰 만료 기준 회원별 유효 세션 수",
        """SELECT user_id, COUNT(*) AS active_session_count FROM sessions
           WHERE expires_at > CAST(strftime('%s','now') AS INTEGER)
           GROUP BY user_id ORDER BY active_session_count DESC, user_id LIMIT 100""",
    ),
    "stores": Preset(
        "매장 목록", "매장 번호, 공개 매장명, 점주 회원 번호",
        """SELECT id AS store_id, name AS store_name, owner_user_id FROM stores
           ORDER BY id DESC LIMIT 100""",
    ),
    "recent_orders": Preset(
        "최근 주문", "주문 번호, 매장·회원 번호, 처리 상태 및 일시",
        """SELECT id AS request_id, store_id, user_id, kind, state,
                  created_at, updated_at FROM store_requests
           WHERE kind = 'order' ORDER BY created_at DESC, id DESC LIMIT 100""",
    ),
    "recent_reservations": Preset(
        "최근 예약", "예약 번호, 매장·회원 번호, 처리 상태 및 일시",
        """SELECT id AS request_id, store_id, user_id, kind, state,
                  created_at, updated_at FROM store_requests
           WHERE kind = 'reservation' ORDER BY created_at DESC, id DESC LIMIT 100""",
    ),
    "daily_chats": Preset(
        "일별 저장 채팅 수", "한국 시간 기준 최근 기록일 최대 30일의 채팅 저장 건수",
        """SELECT date(created_at,'+9 hours') AS date_kst, COUNT(*) AS chat_count
           FROM chats GROUP BY date_kst ORDER BY date_kst DESC LIMIT 30""", True,
    ),
    "ai_usage": Preset(
        "AI 호출 예약 누계", "회원별 호출 예약 수(실패 포함, 성공 응답 수가 아님)",
        """SELECT user_id, COUNT(*) AS reserved_calls FROM live_call_reservations
           GROUP BY user_id ORDER BY reserved_calls DESC, user_id LIMIT 100""",
    ),
    "ai_access": Preset(
        "AI 사용 권한", "회원 번호 및 인공지능 사용 허용 여부",
        "SELECT user_id, allowed FROM ai_access ORDER BY user_id LIMIT 100",
    ),
    "audit_metadata": Preset(
        "회원 관리 이력", "이력 번호, 담당자·대상 회원 번호, 작업 및 일시",
        """SELECT id, actor_id, target_id, action, created_at FROM member_audit
           ORDER BY created_at DESC, id DESC LIMIT 100""",
    ),
}

LABELS = {
    "request_id": "요청 번호", "user_id": "회원 번호", "requested_role": "신청 역할",
    "store_id": "매장 번호", "state": "처리 상태", "created_at": "생성 일시",
    "updated_at": "변경 일시", "role": "역할", "status": "가입 상태",
    "member_count": "회원 수", "active_session_count": "유효 세션 수",
    "store_name": "매장명", "owner_user_id": "점주 회원 번호", "kind": "유형",
    "date_kst": "한국 날짜", "chat_count": "채팅 수", "reserved_calls": "호출 예약 수",
    "allowed": "허용 여부 (1: 허용)", "id": "번호", "actor_id": "담당자 번호",
    "target_id": "대상 회원 번호", "action": "작업",
}

CSS = """
*{box-sizing:border-box}body{margin:0;background:#f0f4f8;color:#17283c;
font:16px/1.55 system-ui,sans-serif}main{max-width:1280px;margin:auto;padding:24px}
header,section,nav{background:white;border:1px solid #dce5ef;border-radius:12px;
padding:20px;margin-bottom:16px}h1{font-size:26px;margin:8px 0}h2{font-size:20px}
p{margin:8px 0}a{color:#165ca8}nav{display:grid;grid-template-columns:
repeat(auto-fit,minmax(190px,1fr));gap:10px}nav a{border:1px solid #c6d9ed;
border-radius:8px;padding:12px;text-decoration:none}nav a[aria-current=page]{
background:#e4efff;border-color:#256bc1}nav small{display:block;color:#52647a}
pre{white-space:pre-wrap;overflow-wrap:anywhere;background:#edf2f8;padding:14px;
border-radius:6px;font-size:13px}table{width:100%;border-collapse:collapse;
font-size:14px}th,td{text-align:left;padding:10px;border-bottom:1px solid #dce5ef;
white-space:nowrap}th{background:#eaf1f8}th small{display:block;font-weight:400}
.scroll{overflow:auto}.muted{color:#52647a}a:focus-visible{outline:3px solid #9b5700}
"""


def open_readonly(path):
    """Open the existing database without write permissions or creation."""
    db = sqlite3.connect(path.resolve().as_uri() + "?mode=ro", uri=True, timeout=2)
    try:
        db.execute("PRAGMA query_only=ON")
    except Exception:
        db.close()
        raise
    return db


def search(path, settings, token, selected):
    """Read one consistent, time-limited snapshot after server authorization."""
    with closing(open_readonly(path)) as db:
        deadline = monotonic() + 2.0
        db.set_progress_handler(lambda: int(monotonic() > deadline), 1000)
        db.execute("BEGIN")
        uid = Auth(db).require_user(token)
        if not settings.admin_managed or not is_admin(db, uid):
            return "ADMIN_FORBIDDEN", 403
        role = db.execute(
            "SELECT role FROM member_accounts WHERE user_id=?", (uid,)
        ).fetchone()
        # Older elected administrators are limited like system administrators.
        detailed = role == ("super_admin",)
        available = {
            key: p for key, p in PRESETS.items() if detailed or p.aggregate
        }
        if selected and selected not in PRESETS:
            return "SEARCH_PRESET_UNKNOWN", 400
        if selected and selected not in available:
            return "ADMIN_FORBIDDEN", 403
        data = {
            "scope": "detail" if detailed else "aggregate",
            "presets": [
                {"id": key, "title": p.title, "description": p.description}
                for key, p in available.items()
            ],
            "selected": selected or None,
            "sql": None, "columns": [], "rows": [], "limit": 100,
        }
        if selected:
            sql = available[selected].sql
            cursor = db.execute(sql)
            data.update(
                sql=sql, columns=[
                    {"name": col[0], "label": LABELS[col[0]]}
                    for col in cursor.description
                ], rows=cursor.fetchmany(100),
                limit=30 if selected == "daily_chats" else 100,
            )
        return data, 200


def render(data):
    """Render an HTML search page without script or unescaped database content."""
    current = data["selected"]
    scope = "상세 조회" if data["scope"] == "detail" else "통계 조회"
    links = "".join(
        f'<a href="?preset={escape(p["id"])}"'
        + (' aria-current="page"' if p["id"] == current else "")
        + f'>{escape(p["title"])}<small>{escape(p["description"])}</small></a>'
        for p in data["presets"]
    )
    result = "<section>위 검색 항목을 선택하면 바로 결과가 표시됩니다.</section>"
    if current:
        headers = "".join(
            f'<th scope="col">{escape(c["label"])}'
            f'<small>{escape(c["name"])}</small></th>'
            for c in data["columns"]
        )
        rows = "".join(
            "<tr>" + "".join(
                "<td>" + escape("—" if v is None else str(v)) + "</td>"
                for v in row
            ) + "</tr>" for row in data["rows"]
        )
        table = (
            f'<div class="scroll"><table><thead><tr>{headers}</tr></thead>'
            f'<tbody>{rows}</tbody></table></div>'
            if rows else "<p>검색 결과가 없습니다.</p>"
        )
        result = (
            f'<section><h2>{escape(PRESETS[current].title)}</h2>'
            f'<p>조회 결과 {len(data["rows"])}건 / 최대 {data["limit"]}건</p>'
            f'{table}<h2>실행한 SQL(검색 명령)</h2>'
            f'<pre>{escape(data["sql"])}</pre>'
            f'<p class="muted">원본 일시는 저장된 값 그대로 표시합니다.</p></section>'
        )
    editor_link = ('<p><a href="/api/admin/data-search/editor">SQL 직접 입력 편집기</a></p>'
                   if data["scope"] == "detail" else "")
    return (
        '<!doctype html><html lang="ko"><head><meta charset="utf-8">'
        '<meta name="viewport" content="width=device-width, initial-scale=1">'
        '<title>운영 데이터 검색</title><link rel="stylesheet" '
        'href="/admin-data-search.css"></head><body><main><header>'
        '<a href="/">챗봇 관리 화면으로 돌아가기</a>'
        f'<h1>운영 데이터 검색</h1><p>관리자 전용 · 읽기 전용 · {scope}</p>'
        '<p class="muted">비밀번호, 인증 토큰, 대화 원문, 주문 상세 내용은 표시하지 않습니다. '
        '최고 관리자는 상세 조회, 시스템 관리자는 통계 조회가 가능합니다.</p>'
        f'{editor_link}</header><nav aria-label="상황별 검색">{links}</nav>{result}</main></body></html>'
    )


def register_admin_search(app, path, settings, session_token, error):
    """Register additive internal search endpoints; preserve the public API."""

    def respond(request, authorization, preset, page=False):
        params = request.query_params
        if set(params) - {"preset"} or len(params.getlist("preset")) > 1:
            return error(request, "INVALID_INPUT", 400)
        data, status = search(path, settings, session_token(authorization), preset)
        if status != 200:
            return error(request, data, status)
        return HTMLResponse(render(data)) if page else data

    @app.get("/api/admin/data-search", include_in_schema=False)
    def admin_data_search(
        request: Request, authorization: str | None = Header(default=None),
        preset: str = Query(default="", max_length=64),
    ):
        return respond(request, authorization, preset)

    @app.get("/api/admin/data-search/page", include_in_schema=False)
    def admin_data_search_page(
        request: Request, authorization: str | None = Header(default=None),
        preset: str = Query(default="", max_length=64),
    ):
        return respond(request, authorization, preset, page=True)

    @app.get("/admin-data-search.css", include_in_schema=False)
    def admin_data_search_style():
        return Response(CSS, media_type="text/css")
