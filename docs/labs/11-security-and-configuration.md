# B7-1 제11장 실습. 보안 및 설정 관리

> Python 3.13.5, FastAPI 0.128.2, HTTPX 0.28.1, Pydantic 2.13.5 격리 시험 9/9 PASS. 실제 외부 연결·브라우저·배포 및 전체 보안 NOT_VERIFIED.

[교안](../chapters/11-security-and-configuration.md) · [평가 안내](../evaluation/EVALUATION_GUIDE.md)

## 실습 11.1 — 임시 설정과 이전 코드

```bash
python3 --version
work=$(mktemp -d) && cd "$work"
python3 -m venv .venv
source .venv/bin/activate
python -m pip install 'fastapi==0.128.2' 'httpx==0.28.1' 'pydantic==2.13.5'
```

설치가 승인된 격리 환경에서만 실행한다. 실패하면 중단한다. 실제 API 키를 입력하지 않는다. 아래 예제는 별도 임시 저장소의 파일 제외 확인 절차이며 본 시험 9건에 포함하지 않는다.

```bash
git init -q
cat > .gitignore <<'EOF'
.env
.venv/
__pycache__/
*.db
EOF
cat > .env.example <<'EOF'
AI_API_KEY=
AI_MODEL=
AI_API_URL=
AI_TIMEOUT_SECONDS=10
DATABASE_URL=
EOF
printf '%s\n' 'AI_API_KEY=PLACEHOLDER_NOT_A_SECRET' > .env
git check-ignore -v .env
git status --short
```

.env.example은 공개 키 이름 예시이다. 실제 키를 넣지 않는다. 저장소 루트의 기존 설정은 변경하지 않는다. 제5~10장과 동일한 DB 및 인증 모듈을 준비한다.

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

## 실습 11.2 — 보안 독립 라우트

```bash
cat > security_lab.py <<'PY'
import math
import os
from contextlib import closing
from pathlib import Path
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError
from pydantic import BaseModel, ConfigDict, Field
from auth import Auth
from chat_store import ChatStore


def read_config(env=None):
    """Read server settings; never include values in error messages."""
    env = os.environ if env is None else env
    for key in ('AI_API_KEY','AI_MODEL','AI_API_URL','DATABASE_URL'):
        if not env.get(key): raise ValueError('missing '+key)
    if not env['AI_API_URL'].startswith('https://'): raise ValueError('invalid AI_API_URL')
    try: timeout = float(env.get('AI_TIMEOUT_SECONDS','10'))
    except ValueError: raise ValueError('invalid timeout') from None
    if not math.isfinite(timeout) or not 0 < timeout <= 120: raise ValueError('invalid timeout')
    return timeout


class Question(BaseModel):
    model_config = ConfigDict(extra='forbid')
    question: str = Field(min_length=1,max_length=2000)


def create_lab(path, root, origin='https://testserver'):
    """Cookie experiment only; require a new isolated test DB path."""
    root, path = Path(root).resolve(), Path(path).resolve()
    if path.parent != root or path.name != 'security-test.db':
        raise ValueError('isolated test DB required')
    app=FastAPI()

    def reply(data, status=200):
        return JSONResponse(data,status_code=status,headers={'Cache-Control':'no-store'})

    @app.exception_handler(RequestValidationError)
    async def invalid(request, exc):
        return reply({'detail':'INVALID_INPUT'},422)

    def token(request):
        return request.cookies.get('__Host-session','')

    @app.get('/me')
    def me(request: Request):
        with closing(ChatStore(str(path))) as store:
            try: rows=Auth(store).my_chats(token(request))
            except PermissionError: return reply({'detail':'AUTH_REQUIRED'},401)
            return reply(rows)

    @app.post('/chat')
    def chat(request: Request, body: Question):
        if request.headers.get('origin') != origin: return reply({'detail':'FORBIDDEN'},403)
        if not body.question.strip(): return reply({'detail':'INVALID_INPUT'},422)
        with closing(ChatStore(str(path))) as store:
            try: Auth(store).save_demo_chat(token(request),body.question,'DEMO')
            except PermissionError: return reply({'detail':'AUTH_REQUIRED'},401)
        return reply({'status':'ok'})

    @app.post('/logout')
    def logout(request: Request):
        if request.headers.get('origin') != origin: return reply({'detail':'FORBIDDEN'},403)
        with closing(ChatStore(str(path))) as store:
            try: Auth(store).logout(token(request))
            except PermissionError: return reply({'detail':'AUTH_REQUIRED'},401)
        response=reply({'status':'ok'})
        response.delete_cookie('__Host-session',path='/',secure=True,httponly=True,samesite='strict')
        return response
    return app


def session_cookie(response, token):
    response.set_cookie('__Host-session',token,secure=True,httponly=True,samesite='strict',path='/')
    return response
PY
```

read_config는 누락과 시간 제한을 검증한다. Question은 추가 필드를 차단한다. Auth는 서버가 관리하는 세션을 검증하며 ChatStore는 본인 기록만 조회한다. Origin은 정확한 테스트 주소와 비교한다. session_cookie는 응답 헤더 생성용 보조 함수이며 로그인 HTTP 라우트 자체는 아니다. 이 모듈은 제9장의 실제 화면·Bearer API를 대체하지 않는다.

## 실습 11.3 — 독립 보안 시험

```bash
cat > test_security.py <<'PY'
import tempfile
import unittest
from contextlib import closing
from pathlib import Path
from fastapi.responses import JSONResponse
from fastapi.testclient import TestClient
from auth import Auth
from chat_store import ChatStore
from security_lab import read_config, create_lab, session_cookie


class SecurityTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp=tempfile.TemporaryDirectory(); cls.path=Path(cls.tmp.name)/'security-test.db'
        with closing(ChatStore(str(cls.path))) as store:
            a=Auth(store); a.register('Alice','demo-password-only'); a.register('Bob','demo-password-only')
            cls.a=a.login('Alice','demo-password-only'); cls.b=a.login('Bob','demo-password-only')
            a.save_demo_chat(cls.a,'private A','A'); a.save_demo_chat(cls.b,'private B','B')
    @classmethod
    def tearDownClass(cls): cls.tmp.cleanup()
    def setUp(self):
        self.client=TestClient(create_lab(self.path,self.tmp.name),base_url='https://testserver')
        self.addCleanup(self.client.close)
    def cookie(self,t): return {'Cookie':'__Host-session='+t}
    def test_config(self):
        e={'AI_API_KEY':'fake','AI_MODEL':'test','AI_API_URL':'https://example.invalid','DATABASE_URL':'test'}
        self.assertEqual(read_config(e),10)
        with self.assertRaisesRegex(ValueError,'missing AI_API_KEY'): read_config({})
        with self.assertRaises(ValueError): read_config(dict(e,AI_TIMEOUT_SECONDS='nan'))
    def test_path(self):
        with self.assertRaises(ValueError): create_lab(Path(self.tmp.name)/'production.db',self.tmp.name)
    def test_cookie_flags(self):
        h=session_cookie(JSONResponse({}), 'fake').headers['set-cookie'].lower()
        for flag in ('secure','httponly','samesite=strict','path=/'): self.assertIn(flag,h)
        self.assertNotIn('domain=',h)
    def test_missing_and_tampered(self):
        self.assertEqual(self.client.get('/me').status_code,401)
        self.assertEqual(self.client.get('/me',headers=self.cookie(self.a+'x')).status_code,401)
    def test_isolation(self):
        r=self.client.get('/me',headers=self.cookie(self.a))
        self.assertIn('private A',r.text); self.assertNotIn('private B',r.text)
        self.assertEqual(r.headers['cache-control'],'no-store')
    def test_origin(self):
        for origin in ('https://evil.invalid',''):
            self.assertEqual(self.client.post('/chat',headers=dict(self.cookie(self.a),Origin=origin),json={'question':'x'}).status_code,403)
    def test_input_redaction(self):
        r=self.client.post('/chat',headers=dict(self.cookie(self.a),Origin='https://testserver'),json={'question':'x','user_id':2,'password':'private-test'})
        self.assertEqual(r.status_code,422); self.assertNotIn('private-test',r.text)
    def test_sql_literal(self):
        q="' OR 1=1 --"
        self.assertEqual(self.client.post('/chat',headers=dict(self.cookie(self.a),Origin='https://testserver'),json={'question':q}).status_code,200)
        self.assertIn(q,self.client.get('/me',headers=self.cookie(self.a)).text)
        self.assertNotIn(q,self.client.get('/me',headers=self.cookie(self.b)).text)
    def test_logout(self):
        with closing(ChatStore(str(self.path))) as store: t=Auth(store).login('Alice','demo-password-only')
        r=self.client.post('/logout',headers=dict(self.cookie(t),Origin='https://testserver'))
        self.assertEqual(r.status_code,200)
        self.assertEqual(self.client.get('/me',headers=self.cookie(t)).status_code,401)
        self.assertEqual(self.client.get('/me',headers=self.cookie(self.a)).status_code,200)
PY
python -W error::ResourceWarning -m unittest -v test_security
sha256sum security_lab.py test_security.py auth.py chat_store.py
```

실제 2026-12-12 격리 시험 9/9 PASS: 설정 누락/비정상 시간, DB 경로 제한, 쿠키 속성, 누락/변조 토큰, 사용자별 격리 및 no-store, Origin 위반, 추가 입력 및 비밀 비노출, SQL 형태 문자열의 매개변수 저장, 로그아웃 후 폐기 및 다른 세션 유지. 실제 임시 SQLite를 사용하며 외부 네트워크 연결이나 실제 키는 사용하지 않았다.
- security_lab.py SHA-256: cb737664761d49fc5f11a304b56c61411ec32205df90a5d10b7088445c2fb362
- test_security.py SHA-256: 18c1ae852795f24ff96bc33af6fabb1ab21e0a05df6dee51b4a561c810ea29e0
- auth.py SHA-256: 7c644a1d4d4adbd03750b76683112ee1b47d1070cdffd8ddb94f98242cf20057
- chat_store.py SHA-256: 4a6d5da8be2ab548f583a101cb50686e85d66625841975f44287e42f6e307050

## 실습 11.4 — 운영 전 점검 및 평가 대비

| 항목 | 상태 |
|---|---|
| 서버 환경 변수 이름 및 제외 규칙 | 실습 문서 준비 |
| 설정 누락/입력 오류/사용자 격리 | 독립 시험 PASS |
| 쿠키 보안 헤더 및 서버 세션 폐기 | 독립 시험 PASS |
| 실제 HTTPS·브라우저·로그인 발급 경로 | NOT_VERIFIED |
| 운영 DB·서비스·로그·비밀관리 통합 | NOT_VERIFIED |

실제 서비스에 적용하기 전 인증 방식과 세션 수명, 제공자 및 환경 변수 연결, 배포 정책을 결정하고 승인한다. 이 실습 코드에 실제 운영 DB 경로나 키를 입력하지 않는다. 테스트 종료 후 임시 폴더의 위치를 확인하여 본인이 만든 파일만 정리한다.

## 사용자 수행 기록

- [ ] 9개 시험 직접 재현 및 실제 출력 보관
- [ ] .env 제외 규칙과 이전 이력 노출의 차이 설명
- [ ] E08/E17/E21~E24 답변 및 근거 확보
- [ ] 실제 환경·날짜·커밋·출력 및 사용자 숙달: NOT_VERIFIED
