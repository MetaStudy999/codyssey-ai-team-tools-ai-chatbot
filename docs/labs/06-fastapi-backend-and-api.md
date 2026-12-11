# B7-1 제6장 실습. FastAPI 백엔드와 API 구현

> Python 3.13.5, FastAPI 0.128.2, httpx 0.28.1, Pydantic 2.13.5에서 TestClient 독립 시험 9/9 PASS. 외부 API/HTTP 쿠키/배포 미검증.

[교안](../chapters/06-fastapi-backend-and-api.md) · [평가 안내](../evaluation/EVALUATION_GUIDE.md)

## 실습 6.1 — 격리 환경 및 의존 코드

```bash
python3 --version
work=$(mktemp -d) && cd "$work"
python3 -m venv .venv
source .venv/bin/activate
python -m pip install 'fastapi==0.128.2' 'httpx==0.28.1' 'pydantic==2.13.5'
```

Python 3.13.5가 실제 시험 환경이다. 이 예제 코드 문법은 Python 3.10 이상을 전제로 한다. 패키지 설치는 승인된 전용 환경에서만 수행한다. 실패 시 중단한다. 위 버전은 재현용 시험 버전이지 운영 의존성을 확정한 것이 아니다. 제4~5장 코드 그대로 준비한다.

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

## 실습 6.2 — FastAPI 앱 팩토리 작성

```bash
cat > api_app.py <<'PY'
import logging
import sqlite3
import uuid
from contextlib import contextmanager
from fastapi import FastAPI, Header, HTTPException, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from pydantic import BaseModel, ConfigDict, Field
from chat_store import ChatStore
from auth import Auth


class Credentials(BaseModel):
    model_config = ConfigDict(extra='forbid')
    name: str = Field(min_length=1, max_length=64)
    password: str = Field(min_length=1, max_length=128)


class Question(BaseModel):
    model_config = ConfigDict(extra='forbid')
    question: str = Field(min_length=1, max_length=2000)


def create_app(db_path, provider):
    """Local training app; provider is an injected test double."""
    app = FastAPI()
    log = logging.getLogger('chapter6')

    @contextmanager
    def session():
        store = ChatStore(db_path)
        try:
            yield store, Auth(store)
        finally:
            store.close()

    @app.exception_handler(RequestValidationError)
    async def invalid(request: Request, exc: RequestValidationError):
        return JSONResponse(status_code=422, content={'detail': 'INVALID_INPUT'})

    def user(auth, authorization):
        if not authorization or not authorization.startswith('Bearer '):
            raise HTTPException(401, 'AUTH_REQUIRED')
        try:
            return auth.require_user(authorization[7:])
        except PermissionError:
            raise HTTPException(401, 'AUTH_REQUIRED') from None

    @app.post('/api/auth/register', status_code=201)
    def register(body: Credentials):
        with session() as (store, auth):
            try:
                uid = auth.register(body.name, body.password)
            except ValueError:
                raise HTTPException(422, 'INVALID_INPUT') from None
            except sqlite3.IntegrityError:
                raise HTTPException(409, 'REGISTRATION_CONFLICT') from None
        return {'user_id': uid}

    @app.post('/api/auth/login')
    def login(body: Credentials):
        with session() as (store, auth):
            try:
                token = auth.login(body.name, body.password)
            except PermissionError:
                raise HTTPException(401, 'AUTH_REQUIRED') from None
        return {'access_token': token, 'token_type': 'bearer'}

    @app.post('/api/chat')
    def chat(body: Question, authorization: str | None = Header(default=None)):
        request_id = uuid.uuid4().hex
        log.info('request_received request_id=%s', request_id)
        with session() as (store, auth):
            uid = user(auth, authorization)
            if not body.question.strip():
                raise HTTPException(422, 'INVALID_INPUT')
            log.info('ai_call_start request_id=%s', request_id)
            try:
                answer = provider(body.question)
            except TimeoutError:
                log.warning('ai_call_failure request_id=%s', request_id)
                raise HTTPException(504, 'AI_TIMEOUT') from None
            except Exception:
                log.warning('ai_call_failure request_id=%s', request_id)
                raise HTTPException(502, 'AI_UNAVAILABLE') from None
            log.info('ai_call_success request_id=%s', request_id)
            try:
                cid = store.save(uid, body.question, answer)
            except sqlite3.Error:
                log.error('db_save_failure request_id=%s', request_id)
                raise HTTPException(503, 'DB_UNAVAILABLE') from None
            log.info('db_save_success request_id=%s', request_id)
        return {'answer': answer, 'chat_id': cid, 'request_id': request_id}

    @app.get('/api/me/chats')
    def chats(authorization: str | None = Header(default=None)):
        with session() as (store, auth):
            uid = user(auth, authorization)
            rows = store.list_for_user(uid)
        return [{'id': r[0], 'created_at': r[1], 'question': r[2], 'answer': r[3]} for r in rows]

    @app.exception_handler(sqlite3.Error)
    async def db_error(request: Request, exc: sqlite3.Error):
        log.error('db_failure')
        return JSONResponse(status_code=503, content={'detail': 'DB_UNAVAILABLE'})

    return app
PY
```

create_app에 임시 DB 경로와 응답 제공 함수를 전달한다. 모델의 Field는 길이 제한, ConfigDict는 추가 입력 거부, HTTPException은 응답 상태 코드를 설정한다. 서버 측 인증 결과로 사용자 ID를 결정하며 요청 ID는 실제 UUID를 사용한다. 외부 AI 키는 필요 없다.

## 실습 6.3 — 실제 HTTP 계약 시험

```bash
cat > test_api_app.py <<'PY'
import tempfile
import unittest
from pathlib import Path
from fastapi.testclient import TestClient
from api_app import create_app

class ApiTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        def provider(question):
            if question == 'timeout':
                raise TimeoutError()
            if question == 'fail':
                raise RuntimeError('private internal detail')
            return 'DEMO: ' + question
        cls.client = TestClient(create_app(str(Path(cls.tmp.name)/'test.db'), provider))
        for name in ('Alice', 'Bob'):
            response = cls.client.post('/api/auth/register', json={'name': name, 'password': 'demo-password-only'})
            assert response.status_code == 201, response.text
            response = cls.client.post('/api/auth/login', json={'name': name, 'password': 'demo-password-only'})
            assert response.status_code == 200, response.text
            setattr(cls, name, {'Authorization': 'Bearer ' + response.json()['access_token']})
    @classmethod
    def tearDownClass(cls):
        cls.client.close(); cls.tmp.cleanup()
    def test_unauthenticated(self):
        self.assertEqual(self.client.post('/api/chat', json={'question':'Q'}).status_code, 401)
        self.assertEqual(self.client.get('/api/me/chats').status_code, 401)
    def test_bad_login(self):
        self.assertEqual(self.client.post('/api/auth/login', json={'name':'Alice','password':'wrong'}).status_code, 401)
    def test_duplicate(self):
        self.assertEqual(self.client.post('/api/auth/register', json={'name':'Alice','password':'demo-password-only'}).status_code,409)
    def test_validation(self):
        for payload in ({'question':' '},{'question':''},{'question':'Q','user_id':2},{'question':'x'*2001}):
            self.assertEqual(self.client.post('/api/chat', headers=self.Alice,json=payload).status_code,422)
    def test_isolation(self):
        for name in ('Alice','Bob'):
            result = self.client.post('/api/chat', headers=getattr(self,name),json={'question':name+' private'})
            self.assertEqual(result.status_code,200)
            self.assertIn('request_id',result.json())
        rows = self.client.get('/api/me/chats',headers=self.Alice).json()
        self.assertIn('Alice private',[r['question'] for r in rows])
        self.assertNotIn('Bob private',[r['question'] for r in rows])
    def test_timeout(self):
        self.assertEqual(self.client.post('/api/chat',headers=self.Alice,json={'question':'timeout'}).status_code,504)
    def test_failure(self):
        r=self.client.post('/api/chat',headers=self.Alice,json={'question':'fail'})
        self.assertEqual(r.status_code,502); self.assertNotIn('private internal detail',r.text)
    def test_tampered(self):
        self.assertEqual(self.client.get('/api/me/chats',headers={'Authorization':self.Alice['Authorization']+'x'}).status_code,401)
    def test_openapi(self):
        self.assertIn('/api/chat',self.client.get('/openapi.json').json()['paths'])
PY
python -m unittest -v test_api_app
sha256sum chat_store.py auth.py api_app.py test_api_app.py
```

TestClient는 외부 서버를 공개하지 않고 ASGI 앱의 HTTP 요청/응답을 시험한다. tempfile은 독립 DB 폴더를 만든다. 가상 비밀번호만 사용한다.

| 시험 | 검증 |
|---|---|
| unauthenticated | 비로그인 질문/조회 거부 |
| bad_login / duplicate | 로그인 실패와 중복 가입 |
| validation | 공백·빈 값·추가 ID·길이 제한 |
| isolation | 로그인 사용자별 저장/조회 |
| timeout / failure | 시험용 제공자 오류 504/502 |
| tampered | 변조 토큰 거부 |
| openapi | API 명세 경로 존재 |

예상 Ran 9 tests, OK. 실제 9건 통과 기록은 아래 참조. DB 오류 응답 코드가 작성되어 있지만 이 시험에서 DB 실패를 강제하는 별도 테스트는 수행하지 않았다.

## 실습 6.4 — API 명세 확인

```bash
python - <<'PY'
from tempfile import TemporaryDirectory
from pathlib import Path
from fastapi.testclient import TestClient
from api_app import create_app
with TemporaryDirectory() as folder:
    with TestClient(create_app(str(Path(folder)/'demo.db'), lambda q: 'DEMO: '+q)) as client:
        print(list(client.get('/openapi.json').json()['paths']))
        print(client.get('/api/me/chats').status_code)
PY
```

예상: 네 경로 목록과 401. 토큰과 실제 비밀번호를 출력하지 않는다. 이 예제는 HTTP 시험용이며 공개 웹 서버나 AI API를 호출하지 않는다.

### 실제 독립 검증 기록

2026-12-12, 별도 컨테이너 Python 3.13.5, FastAPI 0.128.2, httpx 0.28.1, Pydantic 2.13.5. python -m unittest -v test_api_app: 9/9 PASS.
- chat_store.py SHA-256: 4a6d5da8be2ab548f583a101cb50686e85d66625841975f44287e42f6e307050
- auth.py SHA-256: 7c644a1d4d4adbd03750b76683112ee1b47d1070cdffd8ddb94f98242cf20057
- api_app.py SHA-256: 5ef84e1fc8948c440064395dd46e780fa3c997b2f1d7af67cca8087bbe3e22ac
- test_api_app.py SHA-256: c4ff12b6c7b8f8a60ac295806d29dad1c6799a08f561079baa56894aed3c0d58

실제 외부 API 타임아웃, DB 장애 주입, 동시 접속, 쿠키/CSRF, 배포, 전체 사용자 직접 재현은 미검증. 의존성 실패 시 실제 버전과 가상환경 경로를 확인한다. 시험 실패를 이유로 인증 검사를 제거하지 않는다.

## 실제 사용자 수행 기록

- [ ] 9개 시험 직접 재현
- [ ] HTTP 상태 코드와 인증·DB 흐름 설명
- [ ] 환경·날짜·커밋·출력: 미기록
- [ ] 실제 외부 연동 및 사용자 숙달: NOT_VERIFIED

가상환경을 비활성화하고 본인이 만든 임시 폴더만 확인하여 정리한다.
