"""Application factory: compose the backend modules in one place."""

import httpx
from fastapi import FastAPI

from .admin_overview import create_admin_overview_router
from .admin_routes import create_admin_router
from .api_catalog import create_api_catalog_router
from .app_lifespan import create_lifespan
from .auth_routes import create_auth_router
from .business import create_business_router
from .chat_routes import PROVIDER_STATUS, create_chat_router
from .http_middleware import register_http_handlers
from .http_support import CSP, LOG, error, event, session_token
from .membership import create_membership_router, register_membership_exception_handlers
from .schemas import AdminClaim, Approval, Credentials, Limit, Question
from .settings import Settings
from .shops import create_shop_router
from .web_routes import WEB, create_web_router
from .swagger_docs import create_swagger_router

# Keep the existing app module's named models, constants and helpers importable.
__all__ = [
    "create_app", "Settings", "LOG", "CSP", "WEB", "PROVIDER_STATUS",
    "Credentials", "AdminClaim", "Approval", "Limit", "Question",
    "session_token", "event", "error",
]


def create_app(
    settings: Settings | None = None,
    *,
    transport: httpx.AsyncBaseTransport | None = None,
):
    """Create an isolated service with the original public API contract."""
    settings = Settings.from_env() if settings is None else settings
    path = settings.db_path.resolve()
    lifespan = create_lifespan(path, settings, transport)

    app = FastAPI(title="B7-1 AI Chatbot", lifespan=lifespan, docs_url=None, redoc_url=None)
    app.state.membership_enabled = settings.membership_enabled
    app.state.demo_mode = settings.demo_mode

    register_http_handlers(app, path, settings)
    app.include_router(create_web_router(path))
    app.include_router(create_auth_router(app, path, settings))
    app.include_router(create_admin_router(app, path, settings))
    app.include_router(create_chat_router(app, path, settings))
    app.include_router(create_shop_router(app, path, settings, session_token, error, event))
    app.include_router(create_admin_overview_router(path, settings, session_token, error))
    register_membership_exception_handlers(app, error)
    app.include_router(create_membership_router(app, path, settings, session_token, error))
    app.include_router(create_business_router(path, settings, session_token, error, event))
    app.include_router(create_api_catalog_router(app, path, settings, session_token, error))
    app.include_router(create_swagger_router())
    return app
