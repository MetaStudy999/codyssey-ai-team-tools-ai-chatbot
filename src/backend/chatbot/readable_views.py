"""Readable database names for maintainers without renaming live tables.

These views are private SQLite objects, not API endpoints or permission
boundaries. All writes and existing queries still use the physical tables.
"""
import sqlite3

# Explicit column lists preserve the documented field order and prevent an
# unrelated future column from silently becoming part of a named view.
READABLE_VIEWS = {
    "user_credentials": ("credentials", "user_id, salt, digest, rounds"),
    "user_sessions": ("sessions", "token_hash, user_id, expires_at"),
    "membership_requests": (
        "member_requests",
        "id, user_id, requested_role, store_id, store_name, description, reason, "
        "state, created_at, decided_at, decided_by, decision_reason",
    ),
    "membership_audit_logs": (
        "member_audit",
        "id, actor_id, target_id, action, previous, current, reason, request_id, created_at",
    ),
    "ai_user_permissions": ("ai_access", "user_id, allowed"),
    "ai_call_reservations": ("live_call_reservations", "id, user_id, created_at"),
    # One row is a completed question/answer pair, not an individual message.
    "chat_messages": ("chats", "id, user_id, created_at, question, answer"),
    "store_service_requests": (
        "store_requests",
        "id, store_id, user_id, request_key, kind, state, payload, snapshot, "
        "created_at, updated_at",
    ),
}


def create_readable_views(db: sqlite3.Connection) -> None:
    """Create the fixed, read-only aliases in the caller's transaction.

    Reinitialization is safe. A pre-existing conflicting SQL object is never
    replaced or silently accepted. Raising rolls back the caller's transaction.
    """
    for name, (table, columns) in READABLE_VIEWS.items():
        # Identifiers and columns come only from the static mapping above,
        # never an HTTP request or user-supplied SQL.
        definition = f"CREATE VIEW {name} AS SELECT {columns} FROM {table}"
        existing = db.execute(
            "SELECT type, sql FROM sqlite_master WHERE name = ? COLLATE NOCASE",
            (name,),
        ).fetchone()
        if existing is None:
            db.execute(definition)
        elif existing != ("view", definition):
            raise RuntimeError(f"conflicting readable database view: {name}")
