"""FastAPI 앱을 조립하고 기능별 모듈을 연결하는 진입점이다."""

import httpx
from fastapi import FastAPI

from .admin_overview import register_admin_overview
from .admin_routes import register_admin_routes
from .admin_search import register_admin_search
from .admin_sql import register_admin_sql
from .api_catalog import register_api_catalog
from .app_lifespan import build_lifespan
from .auth_routes import register_auth_routes
from .business import register_business_routes
from .chat_routes import PROVIDER_STATUS, register_chat_routes
from .http_middleware import CSP, register_http_middleware
from .http_support import LOG, error, event, session_token
from .membership import register_membership_routes
from .schemas import AdminClaim, Approval, Credentials, Limit, Question
from .settings import Settings
from .shops import register_shop_routes
from .web_routes import WEB, register_web_routes


def create_app(
    settings: Settings | None = None,
    *,
    transport: httpx.AsyncBaseTransport | None = None
):
    """기존 설정·AI 전송기 계약으로 앱을 만들고 기능을 연결한다."""
    settings = Settings.from_env() if settings is None else settings
    path = settings.db_path.resolve()
    lifespan = build_lifespan(settings, path, transport)
    app = FastAPI(
        title="B7-1 AI Chatbot",
        lifespan=lifespan,
        docs_url=None,
        redoc_url=None,
    )
    app.state.membership_enabled = settings.membership_enabled
    app.state.demo_mode = settings.demo_mode

    # 공통 보안 → 화면/상태 → 개별 업무 API 순서로 연결한다.
    register_http_middleware(app, path, settings)
    register_web_routes(app, path)
    register_auth_routes(app, path, settings)
    register_admin_routes(app, path, settings)
    register_chat_routes(app, path, settings)
    register_shop_routes(app, path, settings, session_token, error, event)
    register_admin_overview(app, path, settings, session_token, error)
    register_admin_search(app, path, settings, session_token, error)
    register_admin_sql(app, path, settings, session_token, error)
    register_membership_routes(app, path, settings, session_token, error)
    register_business_routes(app, path, settings, session_token, error, event)
    register_api_catalog(app, path, settings, session_token, error)
    return app
