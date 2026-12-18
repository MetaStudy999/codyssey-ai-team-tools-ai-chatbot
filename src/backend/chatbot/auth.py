"""비밀번호 검증과 만료 가능한 세션 인증을 처리한다."""

import hashlib
import hmac
import secrets
import time
from contextlib import nullcontext


class AccountStateError(PermissionError):
    """회원 승인 상태에 따른 인증 거부 오류를 나타낸다."""

    pass


class Auth:
    """Password verification and independent, expiring device sessions."""

    def __init__(self, db, ttl=900, clock=time.time):
        """DB 연결과 세션 만료 기준을 보관한다."""
        self.db = db
        self.clock = clock
        self.ttl = ttl

    @staticmethod
    def _derive(password, salt, rounds):
        """소금값과 반복 횟수로 비밀번호 검증용 해시를 계산한다."""
        return hashlib.pbkdf2_hmac(
            'sha256', password.encode('utf-8'), salt, rounds
        )

    @staticmethod
    def _token_hash(token):
        """원본 세션 토큰의 SHA-256 해시를 계산한다."""
        return hashlib.sha256(token.encode('utf-8')).hexdigest()

    def register(self, name, password, *, manage_transaction=True):
        """호출자의 트랜잭션에서 계정과 솔트 적용 비밀번호 해시를 생성한다."""
        if not isinstance(name, str) or not 1 <= len(name.strip()) <= 64:
            raise ValueError('invalid name')
        if not isinstance(password, str) or not 12 <= len(password) <= 128:
            raise ValueError('invalid password length')
        salt = secrets.token_bytes(16)
        rounds = 600000
        digest = self._derive(password, salt, rounds)
        with self.db if manage_transaction else nullcontext():
            uid = self.db.execute(
                'INSERT INTO users(name) VALUES (?)', (name.strip(),)
            ).lastrowid
            self.db.execute(
                'INSERT INTO credentials VALUES (?, ?, ?, ?)',
                (uid, salt, digest, rounds),
            )
        return uid

    def login(self, name, password):
        """인증 후 만료 세션을 정리하고 독립 토큰을 발급한다."""
        if (
            not isinstance(name, str)
            or not isinstance(password, str)
            or len(password) > 128
        ):
            raise PermissionError('invalid credentials')
        row = self.db.execute(
            'SELECT u.id, c.salt, c.digest, c.rounds FROM users u '
            'JOIN credentials c ON u.id=c.user_id WHERE u.name=?',
            (name.strip(),),
        ).fetchone()
        # Keep the password derivation work even for an unknown account.
        uid, salt, digest, rounds = row or (None, bytes(16), bytes(32), 600000)
        matches = hmac.compare_digest(
            self._derive(password, salt, rounds), digest
        )
        if uid is None or not matches:
            raise PermissionError('invalid credentials')
        token = secrets.token_urlsafe(32)
        with self.db:
            self.db.execute(
                'DELETE FROM sessions WHERE expires_at <= ?', (self.clock(),)
            )
            self.db.execute(
                'INSERT INTO sessions VALUES (?, ?, ?)',
                (self._token_hash(token), uid, self.clock() + self.ttl),
            )
        return token

    def require_user(self, token, *, allow_pending=False):
        """유효 토큰을 검사하고 명시적 예외 외에는 회원 승인을 요구한다."""
        if not isinstance(token, str) or not 1 <= len(token) <= 128:
            raise PermissionError('authentication required')
        if not token.isascii():
            raise PermissionError('authentication required')
        row = self.db.execute(
            'SELECT user_id, expires_at FROM sessions WHERE token_hash=?',
            (self._token_hash(token),),
        ).fetchone()
        if row is None or self.clock() >= row[1]:
            raise PermissionError('authentication required')
        member = self.db.execute(
            'SELECT status FROM member_accounts WHERE user_id=?', (row[0],)
        ).fetchone()
        if member and member != ('approved',) and not allow_pending:
            raise AccountStateError('ACCOUNT_NOT_APPROVED')
        return row[0]

    def logout(self, token):
        """요청한 기기의 세션만 폐기한다."""
        self.require_user(token, allow_pending=True)
        with self.db:
            self.db.execute(
                'DELETE FROM sessions WHERE token_hash=?',
                (self._token_hash(token),),
            )
