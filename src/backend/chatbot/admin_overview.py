"""Read-only, administrator-only aggregate operational dashboard."""

from datetime import datetime, timedelta, timezone

from fastapi import Header, Request

from .auth import Auth
from . import repositories as repo
from .store import connect, is_admin, effective_cap

KST = timezone(timedelta(hours=9))


def register_admin_overview(app, path, settings, session_token, error):
    """관리자 전용 읽기 통계 경로를 등록한다."""

    @app.get("/api/admin/overview")
    def admin_overview(
        request: Request, authorization: str | None = Header(default=None)
    ):
        # 관리자 권한 확인 후 일관된 통계 스냅샷을 반환한다.
        with connect(path) as db:
            # A consistent read snapshot; no provider calls or changes to
            # operational data.
            db.execute("BEGIN")
            uid = Auth(db).require_user(session_token(authorization))
            if not settings.admin_managed or not is_admin(db, uid):
                return error(request, "ADMIN_FORBIDDEN", 403)
            today = datetime.now(KST).date()
            days = [
                (today - timedelta(days=i)).isoformat()
                for i in range(6, -1, -1)
            ]
            counts, received, users, stores, attempts, approved = (
                repo.overview_counts(db, days)
            )
            cap = effective_cap(db, settings.live_max_calls)
            return {
                "timezone": "Asia/Seoul",
                "generated_at": datetime.now(timezone.utc).isoformat(),
                "metrics": {
                    "users": users,
                    "stores": stores,
                    "saved_chats_today": counts.get(days[-1], 0),
                    "ai_response_rate": None,
                },
                "daily_saved_chats": [
                    {"date": day, "count": counts.get(day, 0)} for day in days
                ],
                "business": {
                    "reservations_today": received.get("reservation", 0),
                    "orders_today": received.get("order", 0),
                },
                "system": {
                    "web": "RESPONDING",
                    "database": "READ_OK",
                    "ai_connection": (
                        "MOCK_MODE"
                        if settings.mode == "mock"
                        else "NOT_CHECKED"
                    ),
                    "ai_mode": settings.mode,
                    "session_seconds": settings.session_seconds,
                    "browser_idle_seconds": settings.browser_idle_seconds,
                    "browser_absolute_seconds": (
                        settings.browser_absolute_seconds
                    ),
                    "ai_timeout_seconds": settings.deadline,
                },
                "usage": {
                    "attempts": attempts,
                    "cap": cap,
                    "hard_cap": settings.live_max_calls,
                    "approved_users": approved,
                    "cost": None,
                },
                "metric_definition": (
                    "Saved question-answer pairs across all accounts, not"
                    " attempted inquiries."
                ),
            }
