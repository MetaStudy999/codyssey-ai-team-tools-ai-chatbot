"""Application factory: compose the backend modules in one place."""

import httpx
from fastapi import FastAPI

from .admin_overview import register_admin_overview
from .admin_routes import register_admin_routes
from .api_catalog import register_api_catalog
from .app_lifespan import create_lifespan
from .auth_routes import register_auth_routes
from .business import register_business_routes
from .chat_routes import PROVIDER_STATUS, register_chat_routes
from .http_middleware import register_http_handlers
from .http_support import CSP, LOG, error, event, session_token
from .membership import register_membership_routes
from .schemas import AdminClaim, Approval, Credentials, Limit, Question
from .settings import Settings
from .shops import register_shop_routes
from .web_routes import WEB, register_web_routes
from .swagger_docs import register_swagger_docs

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
    register_web_routes(app, path)
    register_auth_routes(app, path, settings)
    register_admin_routes(app, path, settings)
    register_chat_routes(app, path, settings)
    register_shop_routes(app, path, settings, session_token, error, event)
    register_admin_overview(app, path, settings, session_token, error)
    register_membership_routes(app, path, settings, session_token, error)
    register_business_routes(app, path, settings, session_token, error, event)
    register_api_catalog(app, path, settings, session_token, error)
    register_swagger_docs(app)
    return app
