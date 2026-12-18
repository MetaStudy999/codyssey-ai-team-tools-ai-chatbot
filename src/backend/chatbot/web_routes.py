"""정적 화면 파일 제공 및 서비스 상태 조회 API를 등록한다."""

from pathlib import Path

from fastapi.responses import FileResponse

from . import repositories as repo
from .store import connect


WEB = Path(__file__).resolve().parents[2] / "frontend"


def register_web_routes(app, path):
    """기존 화면 URL과 상태 확인 URL을 원래 순서대로 등록한다."""
    @app.get("/")
    def index():
        # 채팅 화면을 제공한다.
        return FileResponse(WEB / "chat.html", media_type="text/html")

    @app.get("/chat.js", include_in_schema=False)
    def script():
        """고객 화면 자바스크립트를 제공한다."""
        return FileResponse(WEB / "chat.js", media_type="text/javascript")

    @app.get("/chat.css", include_in_schema=False)
    def style():
        """고객 화면 스타일을 제공한다."""
        return FileResponse(WEB / "chat.css", media_type="text/css")

    @app.get("/owner.js", include_in_schema=False)
    def owner_script():
        """점주 화면 자바스크립트를 제공한다."""
        return FileResponse(WEB / "owner.js", media_type="text/javascript")

    @app.get("/owner.css", include_in_schema=False)
    def owner_style():
        """점주 화면 스타일을 제공한다."""
        return FileResponse(WEB / "owner.css", media_type="text/css")

    @app.get("/system-admin.js", include_in_schema=False)
    def system_admin_script():
        """시스템 관리자 화면 자바스크립트를 제공한다."""
        return FileResponse(
            WEB / "system-admin.js", media_type="text/javascript"
        )

    @app.get("/system-admin.css", include_in_schema=False)
    def system_admin_style():
        """시스템 관리자 화면 스타일을 제공한다."""
        return FileResponse(WEB / "system-admin.css", media_type="text/css")

    @app.get("/business.js", include_in_schema=False)
    def business_script():
        """업무 기능 화면 자바스크립트를 제공한다."""
        return FileResponse(WEB / "business.js", media_type="text/javascript")

    @app.get("/business.css", include_in_schema=False)
    def business_style():
        """업무 기능 화면 스타일을 제공한다."""
        return FileResponse(WEB / "business.css", media_type="text/css")

    @app.get("/healthz")
    def health():
        # 서버의 생존 상태를 반환한다.
        return {"status": "ok"}

    @app.get('/members.js', include_in_schema=False)
    def members_script():
        """회원 관리 화면 자바스크립트를 제공한다."""
        return FileResponse(WEB / 'members.js', media_type='text/javascript')

    @app.get('/members.css', include_in_schema=False)
    def members_style():
        """회원 관리 화면 스타일을 제공한다."""
        return FileResponse(WEB / 'members.css', media_type='text/css')

    @app.get('/api-catalog.js', include_in_schema=False)
    def api_catalog_script():
        """API 목록 화면 자바스크립트를 제공한다."""
        return FileResponse(
            WEB / 'api-catalog.js', media_type='text/javascript'
        )

    @app.get('/api-catalog.css', include_in_schema=False)
    def api_catalog_style():
        """API 목록 화면 스타일을 제공한다."""
        return FileResponse(WEB / 'api-catalog.css', media_type='text/css')

    @app.get('/workspace.js', include_in_schema=False)
    def workspace_script():
        """작업 공간 화면 자바스크립트를 제공한다."""
        return FileResponse(WEB / 'workspace.js', media_type='text/javascript')

    @app.get('/workspace.css', include_in_schema=False)
    def workspace_style():
        """작업 공간 화면 스타일을 제공한다."""
        return FileResponse(WEB / 'workspace.css', media_type='text/css')

    @app.get("/readyz")
    def ready():
        # DB 읽기 가능 여부로 준비 상태를 확인한다.
        with connect(path) as db:
            repo.check_readiness(db)
        return {"status": "ready"}
