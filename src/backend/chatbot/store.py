"""SQLite 스키마, 연결, 상담 저장 및 AI 호출 한도를 관리한다."""

import sqlite3
from contextlib import closing, contextmanager
from datetime import datetime, timezone
from pathlib import Path

SCHEMA = """
CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY, name TEXT UNIQUE NOT NULL
);
CREATE TABLE IF NOT EXISTS credentials (
    user_id INTEGER PRIMARY KEY REFERENCES users(id),
    salt BLOB NOT NULL, digest BLOB NOT NULL, rounds INTEGER NOT NULL
);
CREATE TABLE IF NOT EXISTS sessions (
    token_hash TEXT PRIMARY KEY,
    user_id INTEGER NOT NULL REFERENCES users(id),
    expires_at REAL NOT NULL
);
CREATE INDEX IF NOT EXISTS sessions_expiry ON sessions(expires_at);
CREATE TABLE IF NOT EXISTS browser_sessions (
    token_hash TEXT PRIMARY KEY REFERENCES sessions(token_hash) ON DELETE CASCADE,
    created_at REAL NOT NULL, absolute_expires_at REAL NOT NULL,
    last_activity_at REAL NOT NULL
);
CREATE TABLE IF NOT EXISTS chats (
    id INTEGER PRIMARY KEY,
    user_id INTEGER NOT NULL REFERENCES users(id),
    created_at TEXT NOT NULL,
    question TEXT NOT NULL, answer TEXT NOT NULL
);
CREATE INDEX IF NOT EXISTS chats_user_time ON chats(user_id, created_at, id);
CREATE TABLE IF NOT EXISTS admin_owner (
    singleton INTEGER PRIMARY KEY CHECK(singleton=1),
    user_id INTEGER NOT NULL REFERENCES users(id)
);
CREATE TABLE IF NOT EXISTS ai_access (
    user_id INTEGER PRIMARY KEY REFERENCES users(id),
    allowed INTEGER NOT NULL CHECK(allowed IN (0,1))
);
CREATE TABLE IF NOT EXISTS ai_admin_limit (
    singleton INTEGER PRIMARY KEY CHECK(singleton=1),
    cap INTEGER NOT NULL CHECK(cap BETWEEN 0 AND 100)
);
CREATE TABLE IF NOT EXISTS live_call_reservations (
    id INTEGER PRIMARY KEY,
    user_id INTEGER NOT NULL REFERENCES users(id),
    created_at TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS stores (
    id INTEGER PRIMARY KEY,
    owner_user_id INTEGER NOT NULL UNIQUE REFERENCES users(id),
    name TEXT NOT NULL CHECK(length(trim(name)) BETWEEN 1 AND 100),
    description TEXT NOT NULL DEFAULT '' CHECK(length(description) <= 1000)
);
CREATE TABLE IF NOT EXISTS store_catalogs (
    store_id INTEGER PRIMARY KEY REFERENCES stores(id),
    revision INTEGER NOT NULL CHECK(revision>0),
    content TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS store_chat_context (
    chat_id INTEGER PRIMARY KEY REFERENCES chats(id),
    store_id INTEGER NOT NULL REFERENCES stores(id)
);
CREATE INDEX IF NOT EXISTS store_chat_scope ON store_chat_context(store_id,chat_id);
CREATE TABLE IF NOT EXISTS store_requests (
    id INTEGER PRIMARY KEY,
    store_id INTEGER NOT NULL REFERENCES stores(id),
    user_id INTEGER NOT NULL REFERENCES users(id),
    request_key TEXT NOT NULL,
    kind TEXT NOT NULL CHECK(kind IN ('reservation','order')),
    state TEXT NOT NULL CHECK(state IN ('pending','accepted','rejected','completed','cancelled')),
    payload TEXT NOT NULL,
    snapshot TEXT NOT NULL,
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL,
    UNIQUE(user_id,request_key)
);
CREATE INDEX IF NOT EXISTS store_requests_shop ON store_requests(store_id,id);
CREATE INDEX IF NOT EXISTS store_requests_user ON store_requests(user_id,id);
CREATE TABLE IF NOT EXISTS chat_submissions (
    user_id INTEGER NOT NULL REFERENCES users(id),
    submission_id TEXT NOT NULL,
    chat_id INTEGER NOT NULL REFERENCES chats(id),
    PRIMARY KEY (user_id, submission_id)
);
CREATE TABLE IF NOT EXISTS member_settings (key TEXT PRIMARY KEY, value TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS member_accounts (
    user_id INTEGER PRIMARY KEY REFERENCES users(id),
    role TEXT NOT NULL CHECK(role IN ('customer','store_owner','system_admin','super_admin')),
    status TEXT NOT NULL CHECK(status IN ('pending','approved','rejected','suspended')),
    store_id INTEGER REFERENCES stores(id), display_name TEXT NOT NULL DEFAULT '',
    legacy INTEGER NOT NULL DEFAULT 0 CHECK(legacy IN (0,1)),
    revision INTEGER NOT NULL DEFAULT 1
);
CREATE TABLE IF NOT EXISTS member_requests (
    id INTEGER PRIMARY KEY, user_id INTEGER NOT NULL REFERENCES users(id),
    requested_role TEXT NOT NULL CHECK(requested_role IN ('customer','store_owner','system_admin')),
    store_id INTEGER REFERENCES stores(id), store_name TEXT NOT NULL DEFAULT '',
    description TEXT NOT NULL DEFAULT '', reason TEXT NOT NULL DEFAULT '',
    state TEXT NOT NULL CHECK(state IN ('pending','approved','rejected')),
    created_at TEXT NOT NULL, decided_at TEXT, decided_by INTEGER REFERENCES users(id),
    decision_reason TEXT NOT NULL DEFAULT ''
);
CREATE UNIQUE INDEX IF NOT EXISTS member_one_pending ON member_requests(user_id) WHERE state='pending';
CREATE TABLE IF NOT EXISTS member_audit (
    id INTEGER PRIMARY KEY, actor_id INTEGER NOT NULL REFERENCES users(id),
    target_id INTEGER NOT NULL REFERENCES users(id), action TEXT NOT NULL,
    previous TEXT NOT NULL, current TEXT NOT NULL, reason TEXT NOT NULL,
    request_id TEXT NOT NULL, created_at TEXT NOT NULL
);
"""


def initialize(path: Path):
    """필요한 디렉터리와 SQLite 스키마를 준비한다."""
    path.parent.mkdir(parents=True, exist_ok=True)
    with closing(sqlite3.connect(path, timeout=2)) as db, db:
        db.executescript("BEGIN;\n" + SCHEMA)


@contextmanager
def connect(path: Path):
    """기존 DB를 열고 호출자의 트랜잭션을 커밋 또는 롤백한다."""
    uri = path.resolve().as_uri() + "?mode=rw"
    with closing(sqlite3.connect(uri, uri=True, timeout=2)) as db, db:
        db.execute("PRAGMA foreign_keys = ON")
        yield db


def chat_record(row):
    """상담 조회 행을 API 응답 사전으로 변환한다."""
    return dict(
        zip(("id", "created_at", "question", "answer"), row, strict=True)
    )


class ChatStore:
    """호출자가 관리하는 DB 연결로 상담 내역을 저장하고 조회한다."""

    def __init__(self, db):
        """호출자가 제공한 DB 연결을 보관한다."""
        self.db = db

    def list_for_user(
        self,
        user_id: int,
        recent: int | None = None,
        store_id: int | None = None,
    ):
        """본인·매장 범위를 조회하며 최근 문맥은 시간순으로 반환한다."""
        args = [user_id, store_id]
        query = (
            "SELECT c.id,c.created_at,c.question,c.answer FROM chats c "
            "LEFT JOIN store_chat_context sc ON sc.chat_id=c.id "
            "WHERE c.user_id=? AND sc.store_id IS ? "
        )
        if recent is None:
            return self.db.execute(
                query + "ORDER BY c.created_at,c.id", args
            ).fetchall()
        newest = self.db.execute(
            query + "ORDER BY c.created_at DESC,c.id DESC LIMIT ?",
            [*args, recent],
        ).fetchall()
        return list(reversed(newest))

    def scope_for_chat(self, chat_id):
        """상담의 연결 매장 식별자를 조회한다."""
        row = self.db.execute(
            "SELECT store_id FROM store_chat_context WHERE chat_id=?",
            (chat_id,),
        ).fetchone()
        return row[0] if row else None

    def find_submission(self, user_id: int, submission_id: str):
        """Find a completed submission, not an in-flight provider call."""
        return self.db.execute(
            "SELECT c.id, c.created_at, c.question, c.answer FROM"
            " chat_submissions AS s JOIN chats AS c ON c.id = s.chat_id AND"
            " c.user_id = s.user_id WHERE s.user_id = ? AND"
            " s.submission_id = ?",
            (user_id, submission_id),
        ).fetchone()

    def save(
        self,
        user_id: int,
        question: str,
        answer: str,
        submission_id: str | None = None,
        store_id: int | None = None,
    ):
        """호출자의 트랜잭션 안에서 상담과 선택적 연결 정보를 저장한다."""
        stamp = datetime.now(timezone.utc).isoformat(timespec="microseconds")
        chat_id = self.db.execute(
            "INSERT INTO chats(user_id, created_at, question, answer) VALUES"
            " (?, ?, ?, ?)",
            (user_id, stamp, question, answer),
        ).lastrowid
        if store_id is not None:
            self.db.execute(
                'INSERT INTO store_chat_context(chat_id,store_id) VALUES'
                ' (?,?)',
                (chat_id, store_id),
            )
        if submission_id is not None:
            self.db.execute(
                "INSERT INTO chat_submissions(user_id, submission_id, chat_id)"
                " VALUES (?, ?, ?)",
                (user_id, submission_id, chat_id),
            )
        return chat_id, stamp, question, answer


def reserve_live_call(
    path: Path, user_id: int, limit: int, managed: bool = False
) -> bool | None:
    """원자적 호출 예약: None은 미승인, False는 상한, True는 예약이다."""
    with connect(path) as db:
        db.execute("BEGIN IMMEDIATE")
        if managed:
            allowed = db.execute(
                "SELECT allowed FROM ai_access WHERE user_id=?", (user_id,)
            ).fetchone()
            if allowed != (1,):
                return None
            limit = effective_cap(db, limit)
        used = db.execute(
            "SELECT COUNT(*) FROM live_call_reservations"
        ).fetchone()[0]
        if used >= limit:
            return False
        db.execute(
            "INSERT INTO live_call_reservations(user_id, created_at) VALUES"
            " (?, ?)",
            (user_id, datetime.now(timezone.utc).isoformat()),
        )
        return True


def is_admin(db, uid):
    """기존 계정 또는 승인 회원의 관리자 여부를 확인한다."""
    member = db.execute(
        "SELECT role,status FROM member_accounts WHERE user_id=?", (uid,)
    ).fetchone()
    if member:
        return member[1] == 'approved' and member[0] in (
            'system_admin',
            'super_admin',
        )
    return db.execute(
        "SELECT user_id FROM admin_owner WHERE singleton=1"
    ).fetchone() == (uid,)


def is_store_owner(db, uid):
    """점주의 승인 상태 또는 기존 계정 여부를 확인한다."""
    member = db.execute(
        "SELECT role,status FROM member_accounts WHERE user_id=?", (uid,)
    ).fetchone()
    return member is None or member == ('store_owner', 'approved')


def effective_cap(db, hard_cap):
    """고정 상한과 관리자 상한 중 작은 값을 반환한다."""
    row = db.execute(
        "SELECT cap FROM ai_admin_limit WHERE singleton=1"
    ).fetchone()
    return min(hard_cap, row[0]) if row else hard_cap


def ai_allowed(db, uid, settings):
    """설정에 따라 실제 AI 사용 허용 여부를 확인한다."""
    if settings.admin_managed:
        return db.execute(
            "SELECT allowed FROM ai_access WHERE user_id=?", (uid,)
        ).fetchone() == (1,)
    return uid in settings.live_user_ids
