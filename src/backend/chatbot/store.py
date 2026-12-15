"""SQLite 저장소: 18개 테이블 정의, 연결·트랜잭션, 상담 기록 및 AI 호출 한도."""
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
    """최초 사용 또는 재시작 시 기존 테이블을 삭제하지 않고 스키마를 초기화한다."""
    path.parent.mkdir(parents=True, exist_ok=True)
    with closing(sqlite3.connect(path, timeout=2)) as db, db:
        db.executescript("BEGIN;\n" + SCHEMA)


@contextmanager
def connect(path: Path):
    """기존 DB만 열고 FK 검사를 활성화한다. 정상 종료는 커밋, 예외는 롤백한다."""
    uri = path.resolve().as_uri() + "?mode=rw"
    with closing(sqlite3.connect(uri, uri=True, timeout=2)) as db, db:
        db.execute("PRAGMA foreign_keys = ON")
        yield db


def chat_record(row):
    """상담 저장 행을 기존 API 응답의 이름으로 변환한다."""
    return dict(zip(("id", "created_at", "question", "answer"), row, strict=True))


class ChatStore:
    def __init__(self, db):
        """호출자가 관리하는 DB 연결을 사용한다."""
        self.db = db

    def list_for_user(self, user_id: int, recent: int | None = None, store_id: int | None = None):
        """본인 및 선택한 매장 범위만 읽는다. 최근 상담도 시간순으로 반환한다."""
        query_parameters = [user_id, store_id]
        scoped_query = ("SELECT c.id,c.created_at,c.question,c.answer FROM chats c "
                 "LEFT JOIN store_chat_context sc ON sc.chat_id=c.id "
                 "WHERE c.user_id=? AND sc.store_id IS ? ")
        if recent is None:
            return self.db.execute(scoped_query + "ORDER BY c.created_at,c.id", query_parameters).fetchall()
        newest_first = self.db.execute(scoped_query + "ORDER BY c.created_at DESC,c.id DESC LIMIT ?",
                                 [*query_parameters, recent]).fetchall()
        return list(reversed(newest_first))

    def scope_for_chat(self, chat_id):
        """상담이 공유된 매장 ID를 읽는다. 개인 상담은 None이다."""
        row = self.db.execute("SELECT store_id FROM store_chat_context WHERE chat_id=?",
                              (chat_id,)).fetchone()
        return row[0] if row else None

    def find_submission(self, user_id: int, submission_id: str):
        """완료된 제출 ID에 해당하는 본인 상담을 조회한다. 처리 중인 AI 호출은 대상이 아니다."""
        return self.db.execute(
            "SELECT c.id, c.created_at, c.question, c.answer FROM chat_submissions AS s "
            "JOIN chats AS c ON c.id = s.chat_id AND c.user_id = s.user_id "
            "WHERE s.user_id = ? AND s.submission_id = ?", (user_id, submission_id),
        ).fetchone()

    def save(self, user_id: int, question: str, answer: str,
             submission_id: str | None = None, store_id: int | None = None):
        """질문·답변 한 쌍과 선택적 연결 정보를 호출자 트랜잭션에 함께 저장한다."""
        created_at = datetime.now(timezone.utc).isoformat(timespec="microseconds")
        chat_id = self.db.execute(
            "INSERT INTO chats(user_id, created_at, question, answer) VALUES (?, ?, ?, ?)",
            (user_id, created_at, question, answer),
        ).lastrowid
        # 매장 공유 동의가 있는 상담만 별도 관계를 저장한다.
        if store_id is not None:
            self.db.execute('INSERT INTO store_chat_context(chat_id,store_id) VALUES (?,?)', (chat_id,store_id))
        if submission_id is not None:
            self.db.execute(
                "INSERT INTO chat_submissions(user_id, submission_id, chat_id) VALUES (?, ?, ?)",
                (user_id, submission_id, chat_id),
            )
        return chat_id, created_at, question, answer


def reserve_live_call(path: Path, user_id: int, limit: int, managed: bool = False) -> bool | None:
    """호출 시도를 원자적으로 예약한다. None=권한 없음, False=한도 소진, True=예약 성공."""
    with connect(path) as db:
        db.execute("BEGIN IMMEDIATE")
        if managed:
            permission_row = db.execute("SELECT allowed FROM ai_access WHERE user_id=?", (user_id,)).fetchone()
            if permission_row != (1,):
                return None
            limit = effective_cap(db, limit)
        used_calls = db.execute("SELECT COUNT(*) FROM live_call_reservations").fetchone()[0]
        if used_calls >= limit:
            return False
        db.execute("INSERT INTO live_call_reservations(user_id, created_at) VALUES (?, ?)",
                   (user_id, datetime.now(timezone.utc).isoformat()))
        return True


def is_admin(db, uid):
    """승인된 관리자 역할을 판단하고 기존 관리자 호환 규칙을 유지한다."""
    member = db.execute("SELECT role,status FROM member_accounts WHERE user_id=?", (uid,)).fetchone()
    if member:
        return member[1] == 'approved' and member[0] in ('system_admin', 'super_admin')
    return db.execute("SELECT user_id FROM admin_owner WHERE singleton=1").fetchone() == (uid,)


def is_store_owner(db, uid):
    """승인된 점주 역할 또는 기존 호환 정책을 판단한다."""
    member = db.execute("SELECT role,status FROM member_accounts WHERE user_id=?", (uid,)).fetchone()
    return member is None or member == ('store_owner', 'approved')


def effective_cap(db, hard_cap):
    """서버 상한과 관리자 설정 중 작은 호출 한도를 반환한다."""
    row = db.execute("SELECT cap FROM ai_admin_limit WHERE singleton=1").fetchone()
    return min(hard_cap, row[0]) if row else hard_cap


def ai_allowed(db, uid, settings):
    """관리 모드에서는 DB 허용값을, 기존 모드에서는 허용 목록을 확인한다."""
    if settings.admin_managed:
        return db.execute("SELECT allowed FROM ai_access WHERE user_id=?", (uid,)).fetchone() == (1,)
    return uid in settings.live_user_ids
