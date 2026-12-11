# B7-1 제9장 실습. 웹 챗봇 UI와 사용자 경험

> Python 3.13.5, FastAPI 0.128.2, HTTPX 0.28.1, Pydantic 2.13.5, Playwright 1.57.0, Chromium 144.0.7559.96. 오프라인 브라우저 및 TestClient 9/9 PASS. 실제 네트워크·외부 AI·전체 통합 NOT_VERIFIED.

[교안](../chapters/09-web-chat-ui-and-ux.md) · [평가 안내](../evaluation/EVALUATION_GUIDE.md)

## 실습 9.1 — 독립 환경 및 의존 모듈

```bash
python3 --version
work=$(mktemp -d) && cd "$work"
python3 -m venv .venv
source .venv/bin/activate
python -m pip install 'fastapi==0.128.2' 'httpx==0.28.1' 'pydantic==2.13.5' 'playwright==1.57.0' uvicorn
```

설치 실패 시 중단하고 승인된 환경만 사용한다. 실제 시험은 이미 설치된 브라우저 /usr/bin/chromium을 사용했다. 운영 환경의 전역 설치나 브라우저 보안 정책 변경을 하지 않는다. 다음은 제6장과 동일한 DB/인증/API 코드다.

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

## 실습 9.2 — 웹 화면과 연결

```bash
cat > chat.html <<'HTML'
<!doctype html>
<html lang="ko">
<head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>학습용 AI 챗봇</title>
<meta property="og:title" content="학습용 AI 챗봇"><meta property="og:description" content="로그인 후 질문과 대화 기록을 확인합니다.">
<link rel="icon" href="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 64 64'%3E%3Crect x='8' y='10' width='48' height='40' rx='8' fill='%232565ae'/%3E%3Cpath d='M18 50v8l12-8' fill='%232565ae'/%3E%3C/svg%3E">
<style>
*{box-sizing:border-box}body{font:1rem/1.6 system-ui,sans-serif;margin:0;color:#172333;background:#f5f7fa}main{max-width:48rem;margin:auto;padding:1rem}form,section{background:white;border:1px solid #b9c4d0;border-radius:.5rem;padding:1rem;margin:1rem 0}label{display:block}input,textarea,button{font:inherit;padding:.6rem;border:1px solid #64748b;border-radius:.3rem}input,textarea{width:100%;margin:.25rem 0 .7rem}button{background:#18518b;color:white;margin:.25rem .25rem .25rem 0}button:disabled{opacity:.6}button:focus-visible,input:focus-visible,textarea:focus-visible{outline:3px solid #b45309;outline-offset:2px}li{overflow-wrap:anywhere;white-space:pre-wrap}#status{min-height:1.6em}[hidden]{display:none!important}
</style>
</head><body><main>
<h1>학습용 AI 챗봇</h1><p>질문과 본인 대화 기록을 확인합니다.</p>
<form id="auth"><h2>계정</h2><label for="name">사용자 이름</label><input id="name" autocomplete="username" required maxlength="64"><label for="password">비밀번호</label><input id="password" type="password" autocomplete="current-password" required maxlength="128"><button type="submit">로그인</button><button type="button" id="register">회원가입</button></form>
<p id="status" role="status" aria-live="polite"></p>
<section id="chat" hidden><h2>대화</h2><button id="logout" type="button">화면 로그아웃</button><form id="ask"><label for="question">질문</label><textarea id="question" required maxlength="2000" rows="4"></textarea><button id="send" type="submit">보내기</button></form><button id="refresh" type="button">내 기록 새로고침</button><h3>내 대화 기록</h3><ol id="history"></ol></section>
</main><script>
'use strict';
const $=id=>document.getElementById(id);
let token='', busy=false;
function status(message){$('status').textContent=message;}
async function request(path, body, protectedRoute=false){
  const headers={};
  if(body!==undefined)headers['Content-Type']='application/json';
  if(protectedRoute)headers.Authorization='Bearer '+token;
  const response=await fetch(path,{method:body===undefined?'GET':'POST',headers,body:body===undefined?undefined:JSON.stringify(body),cache:'no-store'});
  if(!response.ok){const e=new Error('request failed');e.code=response.status;throw e;}
  return response.json();
}
function showError(error){
  if(error.code===401){reset();status('로그인 정보를 확인하거나 다시 로그인하세요.');}
  else if(error.code===409)status('이미 등록된 계정입니다.');
  else if(error.code===422)status('입력 내용을 확인하세요.');
  else if(error.code===429)status('요청이 많습니다. 잠시 후 기록을 확인하세요.');
  else status('응답을 확인하지 못했습니다. 기록을 확인한 후 다시 시도하세요.');
}
function reset(){token='';$('chat').hidden=true;$('auth').hidden=false;$('history').replaceChildren();$('question').value='';}
function setBusy(value){busy=value;for(const b of document.querySelectorAll('button'))b.disabled=value;}
async function loadHistory(){const rows=await request('/api/me/chats',undefined,true);$('history').replaceChildren();for(const row of rows){const li=document.createElement('li');li.textContent='질문: '+row.question+'\n응답: '+row.answer;$('history').append(li);}}
async function authenticate(register){if(busy)return;setBusy(true);try{const data={name:$('name').value,password:$('password').value};if(register){await request('/api/auth/register',data);status('가입 완료. 로그인하세요.');}else{const result=await request('/api/auth/login',data);token=result.access_token;$('auth').hidden=true;$('chat').hidden=false;await loadHistory();status('로그인 완료');$('question').focus();}}catch(e){showError(e);}finally{$('password').value='';setBusy(false);}}
$('auth').addEventListener('submit',e=>{e.preventDefault();authenticate(false);});
$('register').addEventListener('click',()=>authenticate(true));
$('logout').addEventListener('click',()=>{reset();status('화면에서 로그아웃했습니다.');$('name').focus();});
$('refresh').addEventListener('click',async()=>{if(busy)return;setBusy(true);try{await loadHistory();status('기록을 확인했습니다.');}catch(e){showError(e);}finally{setBusy(false);}});
$('ask').addEventListener('submit',async e=>{e.preventDefault();if(busy||!token)return;const question=$('question').value.trim();if(!question){status('질문을 입력하세요.');return;}setBusy(true);status('답변을 기다리는 중입니다.');try{await request('/api/chat',{question},true);$('question').value='';await loadHistory();status('답변을 저장했습니다.');}catch(error){showError(error);}finally{setBusy(false);}});
</script></body></html>
HTML
cat > ui_demo.py <<'PY'
from pathlib import Path
from fastapi.responses import HTMLResponse
from api_app import create_app


def create_ui(db_path, provider):
    app = create_app(db_path, provider)
    @app.get('/', response_class=HTMLResponse)
    def index():
        return HTMLResponse(Path(__file__).with_name('chat.html').read_text(encoding='utf-8'),
                            headers={'Cache-Control': 'no-store'})
    return app
PY
```

form의 submit은 기본 이동을 막고 fetch로 같은 서버 API를 호출한다. Authorization은 본인 토큰을 보내며 서버에서 사용자 ID를 결정한다. busy와 disabled는 화면 중복 입력을 줄인다. textContent는 문자로 표시한다. create_ui는 기존 API를 변경하지 않고 루트 경로에 HTML을 반환한다. 실제 토큰/비밀번호는 문서에 넣지 않는다.

## 실습 9.3 — 오프라인 브라우저·HTTP 계약 시험

```bash
cat > test_ui.py <<'PY'
import tempfile
import time
from pathlib import Path
from fastapi.testclient import TestClient
from playwright.sync_api import sync_playwright, expect
from ui_demo import create_ui


def provider(q):
    if q == 'timeout': raise TimeoutError()
    if q == 'slow': time.sleep(0.7)
    return 'DEMO: '+q

with tempfile.TemporaryDirectory() as work:
    with TestClient(create_ui(work+'/demo.db',provider)) as client:
        response=client.get('/')
        assert response.status_code==200 and response.headers['cache-control']=='no-store'
        print('PASS page HTTP contract')
        def bridge(path, options):
            r=client.request(options['method'],path,headers=options['headers'],content=options.get('body'))
            return {'status':r.status_code,'data':r.json()}
        with sync_playwright() as p:
            browser=p.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox'])
            page=browser.new_page(viewport={'width':375,'height':800})
            page.expose_function('localBridge',bridge)
            # Offline test harness: no socket, only in-process HTTP requests.
            shim="<script>window.fetch=async(p,o)=>{const r=await localBridge(p,o);return {ok:r.status>=200&&r.status<300,status:r.status,json:async()=>r.data};};</script>"
            page.set_content(response.text.replace('<head>','<head>'+shim,1))
            expect(page.locator('#chat')).to_be_hidden(); print('PASS unauthenticated screen')
            page.keyboard.press('Tab'); expect(page.locator('#name')).to_be_focused(); print('PASS keyboard entry')
            assert page.evaluate('document.documentElement.scrollWidth <= innerWidth'); print('PASS mobile width')
            def login(name):
                page.locator('#name').fill(name); page.locator('#password').fill('demo-password-only'); page.locator('#register').click(); expect(page.locator('#status')).to_contain_text('가입 완료')
                page.locator('#password').fill('demo-password-only'); page.get_by_role('button',name='로그인',exact=True).click(); expect(page.locator('#chat')).to_be_visible(); expect(page.locator('#status')).to_have_text('로그인 완료')
            login('Alice'); print('PASS register and login')
            page.locator('#question').fill('slow'); page.locator('#send').click(); expect(page.locator('#history')).to_contain_text('DEMO: slow'); print('PASS response and history')
            page.locator('#question').fill('<b>literal</b>'); page.locator('#send').click(); expect(page.locator('#history')).to_contain_text('<b>literal</b>'); assert page.locator('#history b').count()==0; print('PASS literal rendering')
            page.locator('#question').fill('timeout'); page.locator('#send').click(); expect(page.locator('#status')).to_contain_text('응답을 확인하지 못했습니다'); expect(page.locator('#question')).to_have_value('timeout'); print('PASS error preserves question')
            page.locator('#logout').click(); login('Bob'); expect(page.locator('#history')).to_be_empty(); print('PASS isolated history')
            browser.close()
PY
python test_ui.py
sha256sum chat.html ui_demo.py test_ui.py
```

실제 격리 환경에서 localhost 직접 접속은 ERR_BLOCKED_BY_ADMINISTRATOR로 차단되었다. 해당 제한을 해제하지 않았다. 시험은 네트워크 소켓을 사용하지 않고 page.set_content와 시험용 fetch 연결을 이용하여 실제 Chromium의 DOM/키보드/렌더링 및 FastAPI TestClient·임시 SQLite를 연결했다. 시험의 shim은 제품 HTML에 포함되지 않는다. Chromium --no-sandbox는 제한된 격리 컨테이너의 시험 실행 조건이며 일반 사용자/운영 브라우저 설정으로 적용하지 않는다. 다른 브라우저 경로 또는 샌드박스 지원 환경에서는 승인된 실행 환경에 맞춘다.

| 시험 | 실제 결과 |
|---|---|
| HTML HTTP 200 및 no-store | PASS |
| 비로그인 화면 | PASS |
| 최초 Tab 포커스 | PASS |
| 375px 가로 폭 | PASS |
| 회원가입·로그인 | PASS |
| 질문·응답·기록 | PASS |
| HTML 문자열 일반 문자 표시 | PASS |
| 타임아웃 모의 오류 및 질문 유지 | PASS |
| 다른 사용자 기록 분리 | PASS |

실제 독립 시험 2026-12-12, 9/9 PASS. 브라우저 네트워크, 대기 중 버튼 상태의 자동 단언, 전 Tab 순서, 실제 제공자, 서버 로그아웃과 전체 웹 접근성은 미검증.
- chat.html SHA-256: 554b04edb32debf74cc303d6cdb5f666961965414673739c8c7a811d4d3a671a
- ui_demo.py SHA-256: fc0c0853e8cc12834da0d6bb73557fc32d5884c8b31a6001301257c91ce758fe
- test_ui.py SHA-256: bba429653057896e458a5a3667d75c7f8e8dcddc92a99897930895e46b097d53

## 실습 9.4 — 실제 로컬 실행 및 점검 계획

아래는 승인된 사용자 전용 VM에서 로컬 연결이 허용되는 경우의 모의 제공자 실행 예제이다. 외부 AI API와 실제 키를 사용하지 않는다.

```bash
python - <<'PY'
import uvicorn
from ui_demo import create_ui
app = create_ui('practice.db', lambda q: 'DEMO: '+q)
uvicorn.run(app, host='127.0.0.1', port=8766)
PY
```

브라우저에서 http://127.0.0.1:8766/ 를 열어 신규 가상 사용자로 확인한다. 포트 충돌 시 다른 서비스를 종료하지 말고 중단한다. Ctrl+C로 서버를 종료한다. 기존 DB가 없는 임시 폴더에서만 실행한다. 로그인 전/후, 질문, 진행 표시, 실패, 새로고침, Tab 이동, 모바일 폭, OG·파비콘·언어 표기 및 실제 네트워크 재현 결과를 기록한다. 실제 공개 배포는 하지 않는다.

## 사용자 수행 기록

- [ ] 시험 9개 및 실제 로컬 화면 재현
- [ ] UI/UX·사용자별 권한·오류·캐시 정책 설명
- [ ] 환경·날짜·커밋·실제 출력 및 화면 근거 기록
- [ ] 실제 네트워크·서버 로그아웃·외부 AI·사용자 숙달: NOT_VERIFIED
