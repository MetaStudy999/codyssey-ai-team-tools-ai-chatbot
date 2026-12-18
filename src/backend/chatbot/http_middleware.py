"""Cookie session validation, request tracing, security headers, and error handlers."""

import hmac
import logging
import sqlite3
import uuid
from time import perf_counter, time

from fastapi import Request
from fastapi.concurrency import run_in_threadpool
from fastapi.exceptions import RequestValidationError

from .browser_sessions import browser_session, cookie_options, csrf_value, same_origin
from .http_support import CSP, error, event


def register_http_handlers(app, path, settings):
    """Register middleware and exceptions in their original order."""
    # Cookie authentication, CSRF, security headers and request correlation share one boundary.
    @app.middleware("http")
    async def record_request(request: Request, call_next):
        request.state.request_id = uuid.uuid4().hex
        start = perf_counter()
        event(request, "request_received", method=request.method)
        status = 500
        try:
            request.state.browser_session = None
            cookie_name, cookie_secure = cookie_options(request)
            cookie = request.cookies.get(cookie_name)
            cookie_error = None
            if cookie and not request.headers.get('authorization') and request.url.path.startswith('/api/'):
                info = await run_in_threadpool(browser_session, path, cookie, settings)
                if info:
                    unsafe = request.method not in {'GET', 'HEAD', 'OPTIONS'}
                    csrf = request.headers.get('x-b71-csrf', '')
                    if unsafe and (not same_origin(request) or not csrf.isascii() or not hmac.compare_digest(csrf, csrf_value(cookie))):
                        cookie_error = error(request, 'CSRF_FORBIDDEN', 403)
                    else:
                        # A background read never renews the idle window. Explicit user
                        # activity is carried separately, bounded by the absolute expiry.
                        if request.headers.get('x-b71-activity') == '1':
                            info = await run_in_threadpool(browser_session, path, cookie, settings, touch=True)
                        request.state.browser_session = info
                        request.scope['headers'] = [*request.scope['headers'], (b'authorization', ('Bearer '+cookie).encode('ascii'))]
            local_demo = bool(request.client and request.client.host in {'127.0.0.1','::1','testclient'}
                              and (request.url.hostname in {'127.0.0.1','::1','localhost'}
                                   or (request.client.host == 'testclient' and request.url.hostname == 'testserver')))
            if app.state.demo_mode and not local_demo:
                response = error(request, 'DEMO_LOCAL_ONLY', 403)
            elif cookie_error is not None:
                response = cookie_error
            else:
                response = await call_next(request)
            status = response.status_code
            response.headers["X-Request-ID"] = request.state.request_id
            response.headers["Cache-Control"] = "no-store"
            response.headers["X-Content-Type-Options"] = "nosniff"
            response.headers["Content-Security-Policy"] = CSP
            response.headers["Referrer-Policy"] = "no-referrer"
            if request.state.browser_session and response.status_code < 400:
                response.headers['X-B71-Server-Time'] = str(time())
                response.headers['X-B71-Idle-Expires'] = str(request.state.browser_session['idle_expires_at'])
                response.headers['X-B71-Absolute-Expires'] = str(request.state.browser_session['absolute_expires_at'])
            if cookie and (response.status_code == 401 or request.url.path == '/api/auth/logout' and response.status_code == 204):
                response.delete_cookie(cookie_name, path='/', secure=cookie_secure, httponly=True, samesite='lax')
            return response
        finally:
            route = request.scope.get("route")
            event(request, "request_finished", route=getattr(route, "path", None), status=status,
                  elapsed_ms=round((perf_counter() - start) * 1000, 3))

    @app.exception_handler(RequestValidationError)
    async def invalid(request: Request, _exc):
        event(request, "input_invalid")
        return error(request, "INVALID_INPUT", 422)

    @app.exception_handler(PermissionError)
    async def unauthorized(request: Request, _exc):
        event(request, "auth_failure")
        return error(request, "AUTH_REQUIRED", 401, {"WWW-Authenticate": "Bearer"})

    @app.exception_handler(sqlite3.Error)
    async def db_error(request: Request, _exc):
        event(request, "db_failure", logging.WARNING)
        return error(request, "DB_UNAVAILABLE", 503)
