"""Same-origin Swagger UI; API authorization and OpenAPI contract stay unchanged."""

from pathlib import Path

from fastapi import APIRouter
from fastapi.responses import FileResponse, HTMLResponse, Response

ASSETS = Path(__file__).resolve().parents[2] / "frontend" / "swagger-assets"
HTML = """<!doctype html>
<html lang="ko"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>B7-1 AI Chatbot - Swagger UI</title>
<link rel="stylesheet" href="/docs-assets/swagger-ui.css">
</head><body>
<div id="swagger-ui"></div>
<script src="/docs-assets/swagger-ui-bundle.js"></script>
<script src="/docs-assets/init.js"></script>
</body></html>"""
INIT = """SwaggerUIBundle({
    url: "/openapi.json",
    dom_id: "#swagger-ui",
    deepLinking: true,
    filter: true,
    docExpansion: "list",
    validatorUrl: null,
    persistAuthorization: false,
    supportedSubmitMethods: ["get"],
    presets: [SwaggerUIBundle.presets.apis]
});"""


def create_swagger_router():
    """Create API documentation and read-only interactive requests."""
    router = APIRouter()

    @router.get("/docs", include_in_schema=False)
    def swagger_ui():
        return HTMLResponse(HTML)

    @router.get("/docs-assets/init.js", include_in_schema=False)
    def swagger_init():
        return Response(INIT, media_type="application/javascript")

    @router.get("/docs-assets/swagger-ui-bundle.js", include_in_schema=False)
    def swagger_bundle():
        return FileResponse(ASSETS / "swagger-ui-bundle.js", media_type="application/javascript")

    @router.get("/docs-assets/swagger-ui.css", include_in_schema=False)
    def swagger_css():
        return FileResponse(ASSETS / "swagger-ui.css", media_type="text/css")

    return router
