"""Cookie transport for existing sessions; existing bearer clients stay independent."""
# 브라우저 로그인 유지: 쿠키, 요청 위조 방지, 활동/절대 만료.
import hashlib
import hmac
import time

from .auth import Auth
from .store import connect


def cookie_options(request):
    # Only loopback development uses HTTP. Public hosts always get __Host + Secure.
    """공개 서비스는 HTTPS 전용 보안 쿠키 이름을 사용하고 루프백 시험만 HTTP를 허용한다."""
    local = request.url.hostname in {'127.0.0.1', 'localhost', '::1', 'testserver'}
    secure = not local or request.url.scheme == 'https'
    return ('__Host-b71_session' if secure else 'b71_session'), secure


def csrf_value(token):
    """세션 토큰을 이용해 요청 위조 방지(CSRF) 검증값을 만든다."""
    return hmac.new(token.encode('ascii'), b'b71-browser-csrf-v1', hashlib.sha256).hexdigest()


def same_origin(request):
    """쿠키 요청이 현재 서비스의 출처에서 온 것인지 비교한다."""
    origin = request.headers.get('origin', '')
    _, secure = cookie_options(request)
    expected = ('https' if secure else 'http') + '://' + request.headers.get('host', '')
    return origin == expected and request.headers.get('sec-fetch-site') != 'cross-site'


def browser_session(path, token, settings, *, touch=False, now=None):
    """세션 활동/절대 만료를 검사하고 명시적 사용자 활동만 갱신한다."""
    if not isinstance(token, str) or not 20 <= len(token) <= 128 or not token.isascii():
        return None
    now = time.time() if now is None else now
    token_hash = Auth._token_hash(token)
    with connect(path) as db:
        expiry_row = db.execute('SELECT s.expires_at,b.absolute_expires_at FROM sessions s '
                         'JOIN browser_sessions b ON b.token_hash=s.token_hash WHERE s.token_hash=?',
                         (token_hash,)).fetchone()
        if not expiry_row or now >= min(expiry_row):
            return None
        idle_expires_at, absolute_expires_at = expiry_row
        if touch:
            idle_expires_at = min(now + settings.browser_idle_seconds, absolute_expires_at)
            db.execute('UPDATE sessions SET expires_at=? WHERE token_hash=?', (idle_expires_at, token_hash))
            db.execute('UPDATE browser_sessions SET last_activity_at=? WHERE token_hash=?', (now, token_hash))
        return {'authenticated': True, 'token_type': 'cookie', 'csrf_token': csrf_value(token),
                'idle_expires_at': idle_expires_at, 'absolute_expires_at': absolute_expires_at,
                'idle_seconds': settings.browser_idle_seconds, 'absolute_seconds': settings.browser_absolute_seconds,
                'server_now': now}


def login_browser(db, credentials, settings, *, now=None):
    """기존 로그인 인증 후 브라우저 활동·절대 만료 정보를 추가로 저장한다."""
    now = time.time() if now is None else now
    token = Auth(db, ttl=settings.browser_idle_seconds, clock=lambda: now).login(credentials.name, credentials.password)
    with db:
        db.execute('INSERT INTO browser_sessions VALUES (?,?,?,?)',
                   (Auth._token_hash(token), now, now + settings.browser_absolute_seconds, now))
    return token
