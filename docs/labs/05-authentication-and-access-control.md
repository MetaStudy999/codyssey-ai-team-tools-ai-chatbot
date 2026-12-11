# B7-1 제5장 실습. 회원가입·로그인 및 접근 제어

> Python 3.13.5 독립 시험 10/10 PASS. 실제 FastAPI·HTTP 쿠키·AI API·배포 및 사용자 재현 NOT_VERIFIED.

[교안](../chapters/05-authentication-and-access-control.md) · [평가 안내](../evaluation/EVALUATION_GUIDE.md)

## 실습 5.1 — 임시 환경과 제4장 DB 코드

```bash
python3 --version
work=$(mktemp -d) && cd "$work"
printf 'Practice workspace: %s\n' "$work"
```

기존 프로젝트 또는 실제 DB를 열거나 수정하지 않는다. 제4장 코드를 그대로 사용하며 메모리 DB에서만 시험한다.

```bash
cat > chat_store.py <<'PY'
import sqlite3
from datetime import datetime, timezone


class ChatStore:
    """Educational DB layer; user_id must come from server authentication."""
    def __init__(self, path=':memory:'):
        self.db = sqlite3.connect(path)
        self.db.execute('PRAGMA foreign_keys = ON')
        self.db.executescript('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY, name TEXT UNIQUE NOT NULL
        );
        CREATE TABLE IF NOT EXISTS chats (
            id INTEGER PRIMARY KEY,
            user_id INTEGER NOT NULL REFERENCES users(id),
            created_at TEXT NOT NULL,
            question TEXT NOT NULL, answer TEXT NOT NULL
        );
        CREATE INDEX IF NOT EXISTS chats_user_time
            ON chats(user_id, created_at, id);
        ''')

    def create_demo_user(self, name):
        with self.db:
            cur = self.db.execute('INSERT INTO users(name) VALUES (?)', (name,))
            return cur.lastrowid

    def save(self, user_id, question, answer, moment=None):
        if not isinstance(question, str) or not question.strip():
            raise ValueError('empty question')
        moment = datetime.now(timezone.utc) if moment is None else moment
        if moment.tzinfo is None or moment.utcoffset() is None:
            raise ValueError('timezone-aware datetime required')
        stamp = moment.astimezone(timezone.utc).isoformat(timespec='microseconds')
        with self.db:
            cur = self.db.execute(
                'INSERT INTO chats(user_id, created_at, question, answer) VALUES (?, ?, ?, ?)',
                (user_id, stamp, question, answer))
            return cur.lastrowid

    def list_for_user(self, user_id):
        return self.db.execute(
            'SELECT id, created_at, question, answer FROM chats '
            'WHERE user_id = ? ORDER BY created_at, id', (user_id,)).fetchall()

    def close(self):
        self.db.close()
PY
```

## 실습 5.2 — 회원가입 및 세션 모듈

```bash
cat > auth.py <<'PY'
import hashlib
import hmac
import secrets
import time


class Auth:
    """Local educational sessions; HTTP and production controls are separate."""
    def __init__(self, store, clock=time.time, ttl=900):
        self.store = store
        self.db = store.db
        self.clock = clock
        self.ttl = ttl
        self.db.executescript('''
        CREATE TABLE IF NOT EXISTS credentials (
            user_id INTEGER PRIMARY KEY REFERENCES users(id),
            salt BLOB NOT NULL, digest BLOB NOT NULL, rounds INTEGER NOT NULL
        );
        CREATE TABLE IF NOT EXISTS sessions (
            token_hash TEXT PRIMARY KEY,
            user_id INTEGER NOT NULL REFERENCES users(id),
            expires_at REAL NOT NULL
        );
        ''')

    @staticmethod
    def _derive(password, salt, rounds):
        return hashlib.pbkdf2_hmac('sha256', password.encode('utf-8'), salt, rounds)

    @staticmethod
    def _token_hash(token):
        return hashlib.sha256(token.encode('utf-8')).hexdigest()

    def register(self, name, password):
        if not isinstance(name, str) or not 1 <= len(name.strip()) <= 64:
            raise ValueError('invalid name')
        if not isinstance(password, str) or not 12 <= len(password) <= 128:
            raise ValueError('invalid password length')
        salt = secrets.token_bytes(16)
        rounds = 600000
        digest = self._derive(password, salt, rounds)
        with self.db:
            uid = self.db.execute('INSERT INTO users(name) VALUES (?)', (name.strip(),)).lastrowid
            self.db.execute('INSERT INTO credentials VALUES (?, ?, ?, ?)',
                            (uid, salt, digest, rounds))
        return uid

    def login(self, name, password):
        if not isinstance(name, str) or not isinstance(password, str) or len(password) > 128:
            raise PermissionError('invalid credentials')
        row = self.db.execute('SELECT u.id, c.salt, c.digest, c.rounds FROM users u '
                              'JOIN credentials c ON u.id=c.user_id WHERE u.name=?',
                              (name.strip(),)).fetchone()
        if row is None or not hmac.compare_digest(self._derive(password, row[1], row[3]), row[2]):
            raise PermissionError('invalid credentials')
        token = secrets.token_urlsafe(32)
        with self.db:
            self.db.execute('INSERT INTO sessions VALUES (?, ?, ?)',
                            (self._token_hash(token), row[0], self.clock() + self.ttl))
        return token

    def require_user(self, token):
        if not isinstance(token, str) or not 1 <= len(token) <= 128:
            raise PermissionError('authentication required')
        row = self.db.execute('SELECT user_id, expires_at FROM sessions WHERE token_hash=?',
                              (self._token_hash(token),)).fetchone()
        if row is None or self.clock() >= row[1]:
            raise PermissionError('authentication required')
        return row[0]

    def logout(self, token):
        self.require_user(token)
        with self.db:
            self.db.execute('DELETE FROM sessions WHERE token_hash=?', (self._token_hash(token),))

    def my_chats(self, token):
        return self.store.list_for_user(self.require_user(token))

    def save_demo_chat(self, token, question, answer):
        return self.store.save(self.require_user(token), question, answer)
PY
```

secrets는 보안용 무작위 값을 생성한다. hashlib.pbkdf2_hmac은 비밀번호 유도값을 만들고 hmac.compare_digest는 비교에 사용한다. credentials에는 솔트·유도값·반복 횟수를 저장한다. sessions에는 원본 토큰 대신 지문·사용자 ID·만료 시각을 기록한다. SQL 물음표 매개변수로 값을 분리하고 with self.db로 트랜잭션 처리한다. require_user에서 인증 성공 후 user_id를 사용한다. 시계 함수(clock)는 시험 시 만료 경계를 제어할 수 있다.

## 실습 5.3 — 정상·거부·경계 시험

```bash
cat > test_auth.py <<'PY'
import sqlite3
import unittest
from chat_store import ChatStore
from auth import Auth


class AuthTests(unittest.TestCase):
    def setUp(self):
        self.store = ChatStore()
        self.addCleanup(self.store.close)
        self.now = 1000
        self.auth = Auth(self.store, clock=lambda: self.now, ttl=60)
        self.password = 'demo-password-only'
        self.a = self.auth.register('Alice', self.password)

    def login(self):
        return self.auth.login('Alice', self.password)

    def test_login(self):
        self.assertEqual(self.auth.require_user(self.login()), self.a)

    def test_wrong_password(self):
        with self.assertRaises(PermissionError):
            self.auth.login('Alice', 'incorrect')
        with self.assertRaises(PermissionError):
            self.auth.login('Nobody', self.password)

    def test_password_storage(self):
        self.auth.register('Bob', self.password)
        rows = self.store.db.execute('SELECT salt,digest FROM credentials').fetchall()
        self.assertNotEqual(rows[0], rows[1])
        self.assertNotEqual(rows[0][1], self.password.encode())

    def test_duplicate(self):
        with self.assertRaises(sqlite3.IntegrityError):
            self.auth.register('Alice', self.password)
        self.assertEqual(self.store.db.execute('SELECT COUNT(*) FROM users').fetchone()[0], 1)

    def test_bad_input(self):
        with self.assertRaises(ValueError):
            self.auth.register('Bob', 'short')
        with self.assertRaises(ValueError):
            self.auth.register(' ', self.password)

    def test_tampered_and_missing(self):
        token = self.login()
        for bad in (None, '', token + 'x'):
            with self.assertRaises(PermissionError):
                self.auth.my_chats(bad)

    def test_expiry(self):
        token = self.login()
        self.now += 59
        self.assertEqual(self.auth.require_user(token), self.a)
        self.now += 1
        with self.assertRaises(PermissionError):
            self.auth.require_user(token)

    def test_multiple_sessions(self):
        t1, t2 = self.login(), self.login()
        self.assertNotEqual(t1, t2)
        self.auth.logout(t1)
        with self.assertRaises(PermissionError):
            self.auth.require_user(t1)
        self.assertEqual(self.auth.require_user(t2), self.a)

    def test_isolation(self):
        self.auth.register('Bob', self.password)
        a, b = self.login(), self.auth.login('Bob', self.password)
        self.auth.save_demo_chat(a, 'private A', 'A')
        self.auth.save_demo_chat(b, 'private B', 'B')
        self.assertEqual([r[2] for r in self.auth.my_chats(a)], ['private A'])
        self.assertEqual([r[2] for r in self.auth.my_chats(b)], ['private B'])

    def test_token_storage(self):
        token = self.login()
        saved = self.store.db.execute('SELECT token_hash FROM sessions').fetchone()[0]
        self.assertNotEqual(saved, token)
        self.assertEqual(len(saved), 64)
PY
python3 -m unittest -v test_auth
sha256sum chat_store.py auth.py test_auth.py
```

시험 비밀번호는 가상 데이터이다. 실제 계정에 사용하지 않는다.

| 시험 | 검증 |
|---|---|
| login / wrong_password | 정상 로그인·잘못된 자격증명 거부 |
| password_storage / duplicate | 솔트별 유도값·중복 사용자 거부 |
| bad_input | 이름/길이 오류 |
| tampered_and_missing | 변조 또는 누락 세션 거부 |
| expiry | 만료 직전 허용·경계 도달 거부 |
| multiple_sessions | 다중 세션 및 개별 로그아웃 |
| isolation | 사용자별 대화 분리 |
| token_storage | 원본 토큰 대신 지문 저장 |

예상: Ran 10 tests, OK. 실제 웹 인증은 후속 구현이다.

## 실습 5.4 — 사용자별 접근 재현

```bash
python3 - <<'PY'
from chat_store import ChatStore
from auth import Auth
store = ChatStore()
try:
    auth = Auth(store)
    auth.register('Alice', 'demo-password-only')
    auth.register('Bob', 'another-demo-password')
    a = auth.login('Alice', 'demo-password-only')
    b = auth.login('Bob', 'another-demo-password')
    auth.save_demo_chat(a, 'Alice question', 'demo reply')
    auth.save_demo_chat(b, 'Bob question', 'demo reply')
    print('Alice rows:', len(auth.my_chats(a)))
    print('Bob rows:', len(auth.my_chats(b)))
    auth.logout(a)
    try:
        auth.my_chats(a)
    except PermissionError:
        print('Logged out: denied')
finally:
    store.close()
PY
```

예상: 각 1행, 로그아웃 후 denied. 토큰 자체를 출력하지 않는다. 실제 HTTP 요청·쿠키·외부 AI 호출을 하지 않는다.

### 실제 독립 검증 기록

2026-12-12, 별도 컨테이너 Python 3.13.5. python3 -m unittest -v test_min_heap test_graph_log test_auth. 본 모듈 10건 ok, 합산 27건 OK.
- chat_store.py SHA-256: 4a6d5da8be2ab548f583a101cb50686e85d66625841975f44287e42f6e307050
- auth.py SHA-256: 7c644a1d4d4adbd03750b76683112ee1b47d1070cdffd8ddb94f98242cf20057
- test_auth.py SHA-256: d7d13012ad5d243353a5eb753aaef9100b9dcbeae08ee381f5cf33f2608d3de9

사용자 환경·서비스 통합·동시 HTTP 요청·실제 쿠키 및 운영 보안은 미검증. 오류가 발생하면 세션/만료/사용자 일치 및 DB 제약을 확인한다. 로그에 자격증명을 남기거나 운영 DB의 제약을 임의로 해제하지 않는다.

## 실제 사용자 수행 기록

- [ ] 10개 시험 직접 실행 및 결과 기록
- [ ] E21/E22/E24의 개념 및 코드·재현 설명
- [ ] 실행 환경·날짜·Git 커밋·실제 출력: 미기록
- [ ] 전체 인증 통합 및 사용자 숙달: NOT_VERIFIED

원래 저장소로 이동하고 본인이 만든 임시 폴더만 정리한다.
