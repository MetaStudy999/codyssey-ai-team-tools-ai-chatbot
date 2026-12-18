"""Frontend assets, health check, and database readiness routes."""

from pathlib import Path

from fastapi import APIRouter
from fastapi.responses import FileResponse

from . import repositories as repo
from .store import connect


WEB = Path(__file__).resolve().parents[2] / "frontend"


def create_web_router(path):
    """Create frontend routes and service health checks."""
    router = APIRouter()
    @router.get("/")
    def index():
        return FileResponse(WEB / "chat.html", media_type="text/html")

    @router.get("/chat.js", include_in_schema=False)
    def script():
        return FileResponse(WEB / "chat.js", media_type="text/javascript")

    @router.get("/chat.css", include_in_schema=False)
    def style():
        return FileResponse(WEB / "chat.css", media_type="text/css")

    @router.get("/owner.js", include_in_schema=False)
    def owner_script():
        return FileResponse(WEB / "owner.js", media_type="text/javascript")

    @router.get("/owner.css", include_in_schema=False)
    def owner_style():
        return FileResponse(WEB / "owner.css", media_type="text/css")

    @router.get("/system-admin.js", include_in_schema=False)
    def system_admin_script():
        return FileResponse(WEB / "system-admin.js", media_type="text/javascript")

    @router.get("/system-admin.css", include_in_schema=False)
    def system_admin_style():
        return FileResponse(WEB / "system-admin.css", media_type="text/css")

    @router.get("/business.js", include_in_schema=False)
    def business_script():
        return FileResponse(WEB / "business.js", media_type="text/javascript")

    @router.get("/business.css", include_in_schema=False)
    def business_style():
        return FileResponse(WEB / "business.css", media_type="text/css")

    @router.get("/healthz")
    def health():
        return {"status": "ok"}

    @router.get('/members.js', include_in_schema=False)
    def members_script():
        return FileResponse(WEB / 'members.js', media_type='text/javascript')

    @router.get('/members.css', include_in_schema=False)
    def members_style():
        return FileResponse(WEB / 'members.css', media_type='text/css')

    @router.get('/api-catalog.js', include_in_schema=False)
    def api_catalog_script():
        return FileResponse(WEB / 'api-catalog.js', media_type='text/javascript')

    @router.get('/api-catalog.css', include_in_schema=False)
    def api_catalog_style():
        return FileResponse(WEB / 'api-catalog.css', media_type='text/css')

    @router.get('/workspace.js', include_in_schema=False)
    def workspace_script():
        return FileResponse(WEB / 'workspace.js', media_type='text/javascript')

    @router.get('/workspace.css', include_in_schema=False)
    def workspace_style():
        return FileResponse(WEB / 'workspace.css', media_type='text/css')

    @router.get("/readyz")
    def ready():
        with connect(path) as db:
            repo.check_readiness(db)
        return {"status": "ready"}

    return router
