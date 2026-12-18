"""Frontend assets, health check, and database readiness routes."""

from pathlib import Path

from fastapi.responses import FileResponse

from . import repositories as repo
from .store import connect


WEB = Path(__file__).resolve().parents[2] / "frontend"


def register_web_routes(app, path):
    """Register frontend routes and service health checks."""
    @app.get("/")
    def index():
        return FileResponse(WEB / "chat.html", media_type="text/html")

    @app.get("/chat.js", include_in_schema=False)
    def script():
        return FileResponse(WEB / "chat.js", media_type="text/javascript")

    @app.get("/chat.css", include_in_schema=False)
    def style():
        return FileResponse(WEB / "chat.css", media_type="text/css")

    @app.get("/owner.js", include_in_schema=False)
    def owner_script():
        return FileResponse(WEB / "owner.js", media_type="text/javascript")

    @app.get("/owner.css", include_in_schema=False)
    def owner_style():
        return FileResponse(WEB / "owner.css", media_type="text/css")

    @app.get("/system-admin.js", include_in_schema=False)
    def system_admin_script():
        return FileResponse(WEB / "system-admin.js", media_type="text/javascript")

    @app.get("/system-admin.css", include_in_schema=False)
    def system_admin_style():
        return FileResponse(WEB / "system-admin.css", media_type="text/css")

    @app.get("/business.js", include_in_schema=False)
    def business_script():
        return FileResponse(WEB / "business.js", media_type="text/javascript")

    @app.get("/business.css", include_in_schema=False)
    def business_style():
        return FileResponse(WEB / "business.css", media_type="text/css")

    @app.get("/healthz")
    def health():
        return {"status": "ok"}

    @app.get('/members.js', include_in_schema=False)
    def members_script():
        return FileResponse(WEB / 'members.js', media_type='text/javascript')

    @app.get('/members.css', include_in_schema=False)
    def members_style():
        return FileResponse(WEB / 'members.css', media_type='text/css')

    @app.get('/api-catalog.js', include_in_schema=False)
    def api_catalog_script():
        return FileResponse(WEB / 'api-catalog.js', media_type='text/javascript')

    @app.get('/api-catalog.css', include_in_schema=False)
    def api_catalog_style():
        return FileResponse(WEB / 'api-catalog.css', media_type='text/css')

    @app.get('/workspace.js', include_in_schema=False)
    def workspace_script():
        return FileResponse(WEB / 'workspace.js', media_type='text/javascript')

    @app.get('/workspace.css', include_in_schema=False)
    def workspace_style():
        return FileResponse(WEB / 'workspace.css', media_type='text/css')

    @app.get("/readyz")
    def ready():
        with connect(path) as db:
            repo.check_readiness(db)
        return {"status": "ready"}
