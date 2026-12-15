"""Cookie transport for existing sessions; existing bearer clients stay independent."""
import hashlib
import hmac
import time

from .auth import Auth
from .store import connect


def cookie_options(request):
    # Only loopback development uses HTTP. Public hosts always get __Host + Secure.
    local = request.url.hostname in {'127.0.0.1', 'localhost', '::1', 'testserver'}
    secure = not local or request.url.scheme == 'https'
    return ('__Host-b71_session' if secure else 'b71_session'), secure


def csrf_value(token):
    return hmac.new(token.encode('ascii'), b'b71-browser-csrf-v1', hashlib.sha256).hexdigest()


def same_origin(request):
    origin = request.headers.get('origin', '')
    _, secure = cookie_options(request)
    expected = ('https' if secure else 'http') + '://' + request.headers.get('host', '')
    return origin == expected and request.headers.get('sec-fetch-site') != 'cross-site'


def browser_session(path, token, settings, *, touch=False, now=None):
    """Read a browser session; renew only explicit activity within absolute expiry."""
    if not isinstance(token, str) or not 20 <= len(token) <= 128 or not token.isascii():
        return None
    now = time.time() if now is None else now
    token_hash = Auth._token_hash(token)
    with connect(path) as db:
        row = db.execute('SELECT s.expires_at,b.absolute_expires_at FROM sessions s '
                         'JOIN browser_sessions b ON b.token_hash=s.token_hash WHERE s.token_hash=?',
                         (token_hash,)).fetchone()
        if not row or now >= min(row):
            return None
        expires, absolute = row
        if touch:
            expires = min(now + settings.browser_idle_seconds, absolute)
            db.execute('UPDATE sessions SET expires_at=? WHERE token_hash=?', (expires, token_hash))
            db.execute('UPDATE browser_sessions SET last_activity_at=? WHERE token_hash=?', (now, token_hash))
        return {'authenticated': True, 'token_type': 'cookie', 'csrf_token': csrf_value(token),
                'idle_expires_at': expires, 'absolute_expires_at': absolute,
                'idle_seconds': settings.browser_idle_seconds, 'absolute_seconds': settings.browser_absolute_seconds,
                'server_now': now}


def login_browser(db, credentials, settings, *, now=None):
    now = time.time() if now is None else now
    token = Auth(db, ttl=settings.browser_idle_seconds, clock=lambda: now).login(credentials.name, credentials.password)
    with db:
        db.execute('INSERT INTO browser_sessions VALUES (?,?,?,?)',
                   (Auth._token_hash(token), now, now + settings.browser_absolute_seconds, now))
    return token
