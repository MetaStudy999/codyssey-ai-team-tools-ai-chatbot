"""Bounded, read-only SQL editor for approved super administrators."""

from contextlib import closing
from html import escape
import json
import math
import re
import sqlite3
from threading import BoundedSemaphore
from time import monotonic

from fastapi import Header, Request
from fastapi.concurrency import run_in_threadpool
from fastapi.responses import HTMLResponse, Response

from .admin_search import LABELS, PRESETS, open_readonly
from .auth import Auth
from .store import is_admin


MAX_SQL_BYTES = 8192
MAX_BODY_BYTES = 16384
MAX_ROWS = 100
MAX_CELL_CHARS = 500
MAX_RESULT_BYTES = 256 * 1024
MAX_SECONDS = 2.0

# Explicit column allowlist: the editor cannot read excluded metadata even
# through subqueries, joins, aliases, functions, or aggregate expressions.
TABLES = {
    "users": ("회원 식별자", ("id",)),
    "member_accounts": (
        "회원 역할과 상태",
        ("user_id", "role", "status", "store_id", "legacy", "revision"),
    ),
    "member_requests": (
        "가입 승인 요청",
        ("id", "user_id", "requested_role", "store_id", "state",
         "created_at", "decided_at", "decided_by"),
    ),
    "sessions": ("로그인 만료 정보", ("user_id", "expires_at")),
    "stores": ("매장 기본 정보", ("id", "owner_user_id", "name")),
    "store_catalogs": ("매장 카탈로그 버전", ("store_id", "revision")),
    "store_requests": (
        "주문·예약 상태",
        ("id", "store_id", "user_id", "kind", "state",
         "created_at", "updated_at"),
    ),
    "chats": ("상담 저장 정보", ("id", "user_id", "created_at")),
    "store_chat_context": ("매장 상담 연결", ("chat_id", "store_id")),
    "chat_submissions": ("상담 연결 식별자", ("user_id", "chat_id")),
    "ai_access": ("AI 허용 상태", ("user_id", "allowed")),
    "ai_admin_limit": ("AI 호출 제한", ("singleton", "cap")),
    "live_call_reservations": (
        "AI 호출 예약", ("id", "user_id", "created_at")
    ),
    "member_audit": (
        "회원 관리 이력", ("id", "actor_id", "target_id", "action", "created_at")
    ),
}
EXTRA_LABELS = {
    "name": "공개 매장명", "legacy": "기존 회원 여부",
    "revision": "버전 번호", "decided_at": "승인 처리 일시",
    "decided_by": "승인 담당자 번호", "expires_at": "만료 시각(Unix 초)",
    "chat_id": "채팅 번호", "singleton": "설정 행 번호", "cap": "호출 상한",
}
# Only common deterministic/aggregate/date functions needed for SQL practice.
FUNCTIONS = frozenset({
    "count", "sum", "avg", "min", "max", "total", "round", "abs",
    "coalesce", "ifnull", "nullif", "length", "lower", "upper", "trim",
    "ltrim", "rtrim", "substr", "substring", "replace", "instr",
    "like", "glob", "date", "time", "datetime", "strftime", "julianday",
    "unixepoch", "typeof",
})


def label(name):
    """Translate known field names; preserve user-chosen aliases."""
    return EXTRA_LABELS.get(name, LABELS.get(name, name))


def editor_authorizer(action, first, second, database, _source):
    """Deny every SQLite operation except explicitly approved reads."""
    if action == sqlite3.SQLITE_SELECT:
        return sqlite3.SQLITE_OK
    if action == sqlite3.SQLITE_READ:
        table = TABLES.get(first)
        # SQLite reports database=None for an implicit column-free table read
        # (e.g. COUNT(*) or INTEGER PRIMARY KEY). Only allowed tables qualify.
        if table and (
            (database == "main" and second in table[1])
            or (database in (None, "main") and second == "")
        ):
            return sqlite3.SQLITE_OK
    if action == sqlite3.SQLITE_FUNCTION and (second or "").lower() in FUNCTIONS:
        return sqlite3.SQLITE_OK
    return sqlite3.SQLITE_DENY


def authorized(db, settings, token):
    """Check identity and the exact approved super-admin role in the snapshot."""
    uid = Auth(db).require_user(token)
    if not settings.admin_managed or not is_admin(db, uid):
        return False
    role = db.execute(
        "SELECT role FROM member_accounts WHERE user_id=?", (uid,)
    ).fetchone()
    return role == ("super_admin",)


def limit_connection(db):
    """Bound query complexity, SQLite allocations, and attached databases."""
    for category, value in (
        (sqlite3.SQLITE_LIMIT_LENGTH, 65536),
        (sqlite3.SQLITE_LIMIT_SQL_LENGTH, MAX_SQL_BYTES),
        (sqlite3.SQLITE_LIMIT_COLUMN, 24),
        (sqlite3.SQLITE_LIMIT_EXPR_DEPTH, 40),
        (sqlite3.SQLITE_LIMIT_COMPOUND_SELECT, 12),
        (sqlite3.SQLITE_LIMIT_VDBE_OP, 20000),
        (sqlite3.SQLITE_LIMIT_FUNCTION_ARG, 12),
        (sqlite3.SQLITE_LIMIT_LIKE_PATTERN_LENGTH, 1024),
        (sqlite3.SQLITE_LIMIT_ATTACHED, 0),
        (sqlite3.SQLITE_LIMIT_WORKER_THREADS, 0),
    ):
        db.setlimit(category, value)


def checked_sql(value):
    """Validate input size and leading keyword; SQLite enforces the real policy."""
    if not isinstance(value, str) or not value.strip():
        return False
    try:
        if len(value.encode("utf-8")) > MAX_SQL_BYTES or "\x00" in value:
            return False
    except UnicodeEncodeError:
        return False
    # Accept ordinary SQL comments before SELECT/WITH, not EXPLAIN or PRAGMA.
    start = re.sub(r"\A(?:\s+|--[^\n]*(?:\n|$)|/\*.*?\*/)*", "", value,
                   count=1, flags=re.DOTALL)
    return bool(re.match(r"(?:SELECT|WITH)\b", start, flags=re.IGNORECASE))


def safe_cell(value):
    """Bound result cells and ensure JSON-safe values."""
    if isinstance(value, bytes):
        return "[바이너리 값 미표시]", True
    if isinstance(value, str) and len(value) > MAX_CELL_CHARS:
        return value[:MAX_CELL_CHARS] + "…", True
    if isinstance(value, float) and not math.isfinite(value):
        return str(value), False
    return value, False


def query_snapshot(path, settings, token, sql):
    """Execute exactly one approved read within a bounded transaction."""
    with closing(open_readonly(path)) as db:
        deadline = monotonic() + MAX_SECONDS
        db.set_progress_handler(lambda: int(monotonic() > deadline), 1000)
        db.execute("PRAGMA trusted_schema=OFF")
        db.execute("BEGIN")
        if not authorized(db, settings, token):
            return "ADMIN_FORBIDDEN", 403
        if not checked_sql(sql):
            return "SQL_READ_ONLY", 400
        limit_connection(db)
        db.set_authorizer(editor_authorizer)
        try:
            # sqlite3.execute rejects multiple SQL statements.
            cursor = db.execute(sql)
            if cursor.description is None:
                return "SQL_READ_ONLY", 400
            names = [item[0][:100] for item in cursor.description]
            rows, clipped, truncated, size = [], False, False, 0
            for index, row in enumerate(cursor):
                if index == MAX_ROWS or monotonic() > deadline:
                    truncated = True
                    break
                normalized = [safe_cell(value) for value in row]
                values = [item[0] for item in normalized]
                clipped = clipped or any(item[1] for item in normalized)
                row_size = len(json.dumps(values, ensure_ascii=False).encode("utf-8"))
                if size + row_size > MAX_RESULT_BYTES:
                    truncated = True
                    break
                rows.append(values)
                size += row_size
            return {
                "columns": [{"name": name, "label": label(name)} for name in names],
                "rows": rows, "row_count": len(rows), "limit": MAX_ROWS,
                "truncated": truncated, "cells_clipped": clipped,
            }, 200
        except (sqlite3.Error, MemoryError) as exc:
            # Do not expose driver errors or SQL text, even in application logs.
            if (getattr(exc, "sqlite_errorcode", None) == sqlite3.SQLITE_INTERRUPT
                    or monotonic() > deadline):
                return "SQL_TIME_LIMIT", 408
            if getattr(exc, "sqlite_errorcode", None) in (
                sqlite3.SQLITE_BUSY, sqlite3.SQLITE_LOCKED
            ):
                return "SQL_BUSY", 503
            return "SQL_NOT_ALLOWED_OR_INVALID", 400


def editor_page():
    """Build the authorized editor and a guide to permitted schema fields."""
    initial = "SELECT id, name, owner_user_id\nFROM stores\nORDER BY id DESC\nLIMIT 20;"
    options = "".join(
        f'<option value="{escape(p.sql)}">{escape(p.title)}</option>'
        for p in PRESETS.values()
    )
    guide = "".join(
        f"<details><summary>{escape(table)} · {escape(title)}</summary><ul>"
        + "".join(f"<li><code>{escape(col)}</code> — {escape(label(col))}</li>"
                  for col in columns)
        + "</ul></details>" for table, (title, columns) in TABLES.items()
    )
    return (
        '<!doctype html><html lang="ko"><head><meta charset="utf-8">'
        '<meta name="viewport" content="width=device-width, initial-scale=1">'
        '<title>읽기 전용 SQL 편집기</title>'
        '<link rel="stylesheet" href="/admin-data-search.css">'
        '<link rel="stylesheet" href="/admin-sql-editor.css">'
        '<script src="/admin-sql-editor.js" defer></script></head>'
        '<body><main><header><a href="/api/admin/data-search/page">← 상황별 검색</a>'
        '<h1>읽기 전용 SQL 편집기</h1><p>최고관리자 전용 · SQLite3 · SELECT / WITH</p>'
        '<p class="muted">허용 필드만 조회 가능합니다. 최대 100행, 2초 실행 제한. '
        '데이터 변경 명령과 비밀·개인정보 필드는 차단합니다.</p></header>'
        '<div class="editor-layout"><section><h2>SQL 입력</h2>'
        '<label for="sql-example">검색 예제 선택</label>'
        f'<select id="sql-example"><option value="">예제 선택</option>{options}</select>'
        '<form id="sql-form"><label for="sql-input">SQL 검색 명령</label>'
        f'<textarea id="sql-input" rows="10" maxlength="8192" spellcheck="false" required>{escape(initial)}</textarea>'
        '<div class="actions"><button type="submit" id="run-sql">▶ 실행 (Ctrl/⌘ + Enter)</button>'
        '<button type="button" id="clear-sql">지우기</button></div></form>'
        '<p id="query-status" role="status" aria-live="polite">실행 버튼을 누르면 결과가 표시됩니다.</p>'
        '<div class="scroll" id="query-result" aria-label="SQL 조회 결과"></div></section>'
        f'<section><h2>조회 가능한 테이블·필드</h2>{guide}</section></div></main></body></html>'
    )


EDITOR_CSS = """
.editor-layout{display:grid;grid-template-columns:minmax(0,2fr) minmax(250px,1fr);gap:16px}
.editor-layout section{min-width:0}label{display:block;font-weight:600;margin:12px 0 5px}
textarea,select,button{font:inherit;border:1px solid #afc3d9;border-radius:7px;padding:10px}
textarea,select{width:100%;background:#f5f8fc;color:#112c47}
textarea{font-family:ui-monospace,monospace;resize:vertical;min-height:180px}
.actions{display:flex;gap:10px;flex-wrap:wrap;margin:14px 0}
button{cursor:pointer;background:white;color:#165ca8}button[type=submit]{background:#165ca8;color:white}
button:disabled{opacity:.6;cursor:wait}details{padding:7px 0;border-bottom:1px solid #dce5ef}
summary{cursor:pointer;font-weight:600}li{overflow-wrap:anywhere}
#query-result{max-height:540px}#query-result td{white-space:pre-wrap;overflow-wrap:anywhere}
@media(max-width:800px){.editor-layout{display:block}main{padding:12px}}
"""

EDITOR_JS = """
'use strict';
const input = document.getElementById('sql-input');
const form = document.getElementById('sql-form');
const run = document.getElementById('run-sql');
const statusText = document.getElementById('query-status');
const result = document.getElementById('query-result');
const messages = {
  AUTH_REQUIRED: '로그인이 만료되었습니다. 챗봇에서 다시 로그인하세요.',
  ADMIN_FORBIDDEN: '최고관리자 권한이 필요합니다.',
  CSRF_FORBIDDEN: '보안 확인에 실패했습니다. 다시 로그인하세요.',
  SQL_READ_ONLY: 'SELECT 또는 WITH 조회 명령만 입력할 수 있습니다.',
  SQL_NOT_ALLOWED_OR_INVALID: 'SQL 문법 또는 조회 권한을 확인하세요. 허용된 테이블·필드만 사용할 수 있습니다.',
  SQL_TIME_LIMIT: '실행 시간 제한을 초과했습니다. 검색 조건을 좁혀 주세요.',
  SQL_BUSY: '다른 조회가 진행 중입니다. 잠시 후 다시 실행하세요.',
  INVALID_INPUT: 'SQL 입력 크기 또는 요청 형식을 확인하세요.'
};
document.getElementById('sql-example').addEventListener('change', e => {
  if (e.target.value) input.value = e.target.value;
});
document.getElementById('clear-sql').addEventListener('click', () => {
  input.value = ''; result.replaceChildren(); statusText.textContent = 'SQL을 입력하세요.';
  input.focus();
});
input.addEventListener('keydown', e => {
  if ((e.ctrlKey || e.metaKey) && e.key === 'Enter') {
    e.preventDefault(); if (!run.disabled) form.requestSubmit();
  }
});
function appendText(parent, tag, value) {
  const element = document.createElement(tag);
  element.textContent = String(value);
  parent.append(element);
  return element;
}
form.addEventListener('submit', async e => {
  e.preventDefault(); if (run.disabled) return;
  run.disabled = true; result.replaceChildren(); statusText.textContent = '조회 중…';
  try {
    const session = await fetch('/api/auth/session', {credentials: 'same-origin', cache: 'no-store'});
    if (!session.ok) throw new Error('AUTH_REQUIRED');
    const sessionData = await session.json();
    if (!sessionData.csrf_token) throw new Error('AUTH_REQUIRED');
    const response = await fetch('/api/admin/data-search/sql', {
      method: 'POST', credentials: 'same-origin', cache: 'no-store',
      headers: {'Content-Type': 'application/json', 'X-B71-CSRF': sessionData.csrf_token},
      body: JSON.stringify({sql: input.value})
    });
    const data = await response.json();
    if (!response.ok) throw new Error(data.detail);
    statusText.textContent = '조회 결과 ' + data.row_count + '건'
      + (data.truncated ? ' · 결과 상한으로 일부만 표시' : '')
      + (data.cells_clipped ? ' · 긴 값 일부 생략' : '');
    const table = document.createElement('table');
    const header = table.createTHead().insertRow();
    data.columns.forEach(col => {
      const th = appendText(header, 'th', col.label);
      th.scope = 'col';
      if (col.name !== col.label) appendText(th, 'small', col.name);
    });
    const body = table.createTBody();
    data.rows.forEach(values => {
      const row = body.insertRow();
      values.forEach(value => appendText(row, 'td', value === null ? 'NULL' : value));
    });
    result.append(table);
  } catch (err) {
    statusText.textContent = messages[err.message] || '조회할 수 없습니다. 다시 시도해 주세요.';
  } finally { run.disabled = false; }
});
"""


async def read_query_body(request):
    """Read bounded JSON only; do not put SQL in URL or echo invalid input."""
    if request.query_params or request.headers.get("content-type", "").split(";")[0].strip().lower() != "application/json":
        return None
    raw = bytearray()
    async for chunk in request.stream():
        if len(raw) + len(chunk) > MAX_BODY_BYTES:
            return None
        raw.extend(chunk)
    try:
        data = json.loads(raw)
    except (ValueError, UnicodeError, RecursionError):
        return None
    if not isinstance(data, dict) or set(data) != {"sql"} or not isinstance(data["sql"], str):
        return None
    return data["sql"]


def register_admin_sql(app, path, settings, session_token, error):
    """Register internal editor routes without changing the existing API schema."""
    slots = BoundedSemaphore(2)

    @app.get("/api/admin/data-search/editor", include_in_schema=False)
    def sql_editor(request: Request, authorization: str | None = Header(default=None)):
        with closing(open_readonly(path)) as db:
            db.execute("BEGIN")
            if not authorized(db, settings, session_token(authorization)):
                return error(request, "ADMIN_FORBIDDEN", 403)
        return HTMLResponse(editor_page())

    @app.post("/api/admin/data-search/sql", include_in_schema=False)
    async def sql_execute(request: Request, authorization: str | None = Header(default=None)):
        sql = await read_query_body(request)
        if sql is None:
            return error(request, "INVALID_INPUT", 400)
        if not slots.acquire(blocking=False):
            return error(request, "SQL_BUSY", 429)
        try:
            data, status = await run_in_threadpool(
                query_snapshot, path, settings, session_token(authorization), sql
            )
        finally:
            slots.release()
        return data if status == 200 else error(request, data, status)

    @app.get("/admin-sql-editor.js", include_in_schema=False)
    def sql_editor_script():
        return Response(EDITOR_JS, media_type="application/javascript")

    @app.get("/admin-sql-editor.css", include_in_schema=False)
    def sql_editor_style():
        return Response(EDITOR_CSS, media_type="text/css")
