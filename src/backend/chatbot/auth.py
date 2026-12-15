"""인증: 비밀번호 해시 검증, 로그인 토큰 발급·검사·폐기. 회원 승인 여부도 확인."""
import hashlib
import hmac
import secrets
import time
from contextlib import nullcontext


class AccountStateError(PermissionError):
    pass


class Auth:
    """Password verification and independent, expiring device sessions."""
    def __init__(self, db, ttl=900, clock=time.time):
        """연결된 DB, 세션 유효 시간과 시각 함수를 보관한다. 시각 함수는 만료 시험에도 사용한다."""
        self.db = db
        self.clock = clock
        self.ttl = ttl

    @staticmethod
    def _derive(password, salt, rounds):
        """난수와 반복 수를 사용해 비밀번호 검증값(PBKDF2-HMAC-SHA256)을 만든다."""
        return hashlib.pbkdf2_hmac('sha256', password.encode('utf-8'), salt, rounds)

    @staticmethod
    def _token_hash(token):
        """원문 로그인 토큰 대신 저장·비교할 SHA-256 검증값을 만든다."""
        return hashlib.sha256(token.encode('utf-8')).hexdigest()

    def register(self, name, password, *, manage_transaction=True):
        """사용자와 비밀번호 해시를 생성한다. 호출자가 트랜잭션을 관리할 수도 있다."""
        if not isinstance(name, str) or not 1 <= len(name.strip()) <= 64:
            raise ValueError('invalid name')
        if not isinstance(password, str) or not 12 <= len(password) <= 128:
            raise ValueError('invalid password length')
        salt = secrets.token_bytes(16)
        rounds = 600000
        password_digest = self._derive(password, salt, rounds)
        with self.db if manage_transaction else nullcontext():
            user_id = self.db.execute('INSERT INTO users(name) VALUES (?)', (name.strip(),)).lastrowid
            self.db.execute('INSERT INTO credentials VALUES (?, ?, ?, ?)',
                            (user_id, salt, password_digest, rounds))
        return user_id

    def login(self, name, password):
        """비밀번호 확인 → 만료 세션 정리 → 새 로그인 토큰 발급 순서로 처리한다."""
        if not isinstance(name, str) or not isinstance(password, str) or len(password) > 128:
            raise PermissionError('invalid credentials')
        credential_row = self.db.execute('SELECT u.id, c.salt, c.digest, c.rounds FROM users u '
                              'JOIN credentials c ON u.id=c.user_id WHERE u.name=?',
                              (name.strip(),)).fetchone()
        # Keep the password derivation work even for an unknown account.
        user_id, salt, password_digest, rounds = credential_row or (None, bytes(16), bytes(32), 600000)
        password_matches = hmac.compare_digest(self._derive(password, salt, rounds), password_digest)
        if user_id is None or not password_matches:
            raise PermissionError('invalid credentials')
        token = secrets.token_urlsafe(32)
        with self.db:
            self.db.execute('DELETE FROM sessions WHERE expires_at <= ?', (self.clock(),))
            self.db.execute('INSERT INTO sessions VALUES (?, ?, ?)',
                            (self._token_hash(token), user_id, self.clock() + self.ttl))
        return token

    def require_user(self, token, *, allow_pending=False):
        """만료되지 않은 토큰과 회원 승인 상태를 검사한다. 명시적 예외만 허용한다."""
        if not isinstance(token, str) or not 1 <= len(token) <= 128:
            raise PermissionError('authentication required')
        if not token.isascii():
            raise PermissionError('authentication required')
        session_row = self.db.execute('SELECT user_id, expires_at FROM sessions WHERE token_hash=?',
                              (self._token_hash(token),)).fetchone()
        if session_row is None or self.clock() >= session_row[1]:
            raise PermissionError('authentication required')
        member_status = self.db.execute('SELECT status FROM member_accounts WHERE user_id=?', (session_row[0],)).fetchone()
        if member_status and member_status != ('approved',) and not allow_pending:
            raise AccountStateError('ACCOUNT_NOT_APPROVED')
        return session_row[0]

    def logout(self, token):
        """현재 요청의 세션만 폐기한다. 다른 기기의 로그인은 유지한다."""
        self.require_user(token, allow_pending=True)
        with self.db:
            self.db.execute('DELETE FROM sessions WHERE token_hash=?', (self._token_hash(token),))
