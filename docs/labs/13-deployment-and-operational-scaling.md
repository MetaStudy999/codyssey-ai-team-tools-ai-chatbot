# B7-1 제13장 실습. 외부 배포 및 운영 확장

> 격리 Python 3.13.5 / FastAPI 0.128.2 / HTTPX 0.28.1 / Pydantic 2.13.5. 신규 배포 준비 7/7 및 기존 통합 8/8 PASS. 실제 Docker·외부 배포·AI 호출 NOT_VERIFIED.

[교안](../chapters/13-deployment-and-operational-scaling.md) · [평가 안내](../evaluation/EVALUATION_GUIDE.md)

## 실습 13.1 — 독립 환경과 앞 장 코드

새 임시 폴더를 만들고 [제12장 실습](12-integration-and-quality-verification.md)의 chat_store.py, auth.py, context_provider.py, async_provider.py, chat.html, integrated_app.py 및 test_integrated.py를 그대로 작성한다. 승인된 격리 가상환경의 패키지 버전을 유지한다. 실제 키·운영 DB를 사용하지 않는다.

```bash
python3 --version
python -c 'import fastapi,httpx,pydantic; print(fastapi.__version__,httpx.__version__,pydantic.__version__)'
command -v docker || echo 'Docker not installed'
```

이번 실제 시험 환경에는 Docker 명령이 없었다. 설치, 이미지 다운로드, 클라우드 접속 및 비용 발생 작업을 하지 않았다.

## 실습 13.2 — 배포 준비 및 캐시 검증 앱

```bash
cat > deployment_lab.py <<'PY'
import hashlib
import sqlite3
from contextlib import closing
from pathlib import Path

import httpx
from fastapi.responses import JSONResponse, Response
from auth import Auth
from chat_store import ChatStore
from integrated_app import create_app


ASSET = b'body { font-family: system-ui, sans-serif; }\n'


def asset_name(content):
    """Content-addressed immutable asset; different bytes get a new URL."""
    return 'release-' + hashlib.sha256(content).hexdigest() + '.css'


def create_deployment_lab(path):
    """Offline release rehearsal only; do not expose as an AI service."""
    path = Path(path).resolve()
    if path.name != 'deployment-test.db' or not path.parent.is_dir():
        raise ValueError('dedicated test DB required')
    with closing(ChatStore(str(path))) as store:
        Auth(store)

    async def fake(request):
        return httpx.Response(200, json={'choices': [{'message': {'content': 'DEMO'}}]})

    app = create_app(str(path), httpx.MockTransport(fake))
    name = asset_name(ASSET)

    @app.middleware('http')
    async def cache_policy(request, call_next):
        response = await call_next(request)
        if not (request.url.path == '/assets/' + name and response.status_code == 200):
            response.headers['Cache-Control'] = 'no-store'
        return response

    @app.get('/health/live')
    def live():
        return {'status': 'alive'}

    @app.get('/health/ready')
    def ready():
        try:
            with closing(sqlite3.connect(path.as_uri() + '?mode=ro', uri=True, timeout=0.2)) as db:
                db.execute('SELECT id FROM users LIMIT 1').fetchone()
                db.execute('SELECT id FROM chats LIMIT 1').fetchone()
                db.execute('SELECT token_hash FROM sessions LIMIT 1').fetchone()
                db.execute('SELECT user_id FROM credentials LIMIT 1').fetchone()
        except sqlite3.Error:
            return JSONResponse({'status': 'not_ready'}, status_code=503)
        return {'status': 'ready'}

    @app.get('/release-info')
    def release_info():
        return {'asset': '/assets/' + name, 'mode': 'offline-demo'}

    @app.get('/assets/{requested}')
    def asset(requested: str):
        if requested != name:
            return JSONResponse({'detail': 'not found'}, status_code=404)
        return Response(ASSET, media_type='text/css',
                        headers={'Cache-Control': 'public, max-age=31536000, immutable'})
    return app
PY
```

create_deployment_lab은 전용 이름 deployment-test.db와 기존 임시 폴더를 요구한다. 경로 이름 검사는 실수 방지 장치일 뿐 보안 격리 경계가 아니다. 매 시험 새 폴더를 사용한다. 준비 상태는 읽기 전용 SQLite 연결 및 테이블 조회, 살아 있는 상태는 앱의 응답 여부만 확인한다. 실제 외부 모델 호출은 하지 않는다.

## 실습 13.3 — 상태 확인 및 캐시 계약 독립 시험

```bash
cat > test_deployment.py <<'PY'
import sqlite3
import unittest
from contextlib import closing
from pathlib import Path
from tempfile import TemporaryDirectory
from fastapi.testclient import TestClient
from deployment_lab import ASSET, asset_name, create_deployment_lab


class DeploymentTests(unittest.TestCase):
    def setUp(self):
        self.tmp = TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.path = Path(self.tmp.name) / 'deployment-test.db'
        self.client = TestClient(create_deployment_lab(self.path))
        self.client.__enter__()
        self.addCleanup(self.client.__exit__, None, None, None)

    def test_health(self):
        for route in ('live', 'ready'):
            response = self.client.get('/health/' + route)
            self.assertEqual(response.status_code, 200)
            self.assertEqual(response.headers['cache-control'], 'no-store')

    def test_db_unready(self):
        with closing(sqlite3.connect(self.path)) as db, db:
            db.execute('DROP TABLE sessions')
        response = self.client.get('/health/ready')
        self.assertEqual(response.status_code, 503)
        self.assertEqual(response.json(), {'status': 'not_ready'})
        self.assertEqual(self.client.get('/health/live').status_code, 200)

    def test_private_cache(self):
        for path in ('/', '/api/me/chats', '/release-info'):
            response = self.client.get(path)
            self.assertEqual(response.headers['cache-control'], 'no-store')
        self.assertEqual(self.client.get('/api/me/chats').status_code, 401)

    def test_versioned_asset(self):
        url = self.client.get('/release-info').json()['asset']
        response = self.client.get(url)
        self.assertEqual(response.content, ASSET)
        self.assertEqual(response.headers['cache-control'], 'public, max-age=31536000, immutable')
        self.assertNotEqual(asset_name(ASSET), asset_name(ASSET + b' '))

    def test_unknown_asset(self):
        response = self.client.get('/assets/old.css')
        self.assertEqual(response.status_code, 404)
        self.assertEqual(response.headers['cache-control'], 'no-store')

    def test_offline_chat(self):
        data = {'name': 'Demo', 'password': 'demo-password-only'}
        self.assertEqual(self.client.post('/api/auth/register', json=data).status_code, 201)
        token = self.client.post('/api/auth/login', json=data).json()['access_token']
        headers = {'Authorization': 'Bearer ' + token}
        response = self.client.post('/api/chat', headers=headers, json={'question': 'hello'})
        self.assertEqual(response.json()['answer'], 'DEMO')
        self.assertEqual(response.headers['cache-control'], 'no-store')
        self.assertEqual(len(self.client.get('/api/me/chats', headers=headers).json()), 1)

    def test_wrong_path(self):
        with self.assertRaises(ValueError):
            create_deployment_lab(Path(self.tmp.name) / 'production.db')
PY
python -W error::ResourceWarning -m unittest -v test_deployment
python -W error::ResourceWarning -m unittest -v test_integrated
sha256sum deployment_lab.py test_deployment.py integrated_app.py test_integrated.py chat_store.py auth.py context_provider.py async_provider.py chat.html
```

실제 결과(2026-12-12 KST, Python 3.13.5): 신규 7/7 PASS(Ran 7 tests in 0.390s), 기존 통합 8/8 PASS(Ran 8 tests in 0.604s), 합계 15/15. 시간은 시험 전체 경과이며 서비스 지연이 아니다.

| 시험 | 검증 |
|---|---|
| health | live/ready 200 및 no-store |
| db_unready | 임시 DB의 sessions 테이블 제거 후 ready 503/live 200 |
| private_cache | HTML/비공개 경로/릴리스 정보 no-store 및 비로그인 거부 |
| versioned_asset | 공개 CSS 내용·장기 캐시 헤더·내용 변경 시 새 지문 |
| unknown_asset | 이전 자산 404 및 no-store |
| offline_chat | 모의 응답 및 실제 임시 DB 저장·조회 |
| wrong_path | 운영 파일 이름 사용 거부 |

테이블 제거는 자동 생성한 시험 DB에만 적용하며 운영 DB에 실행하지 않는다. 기존 통합 시험은 제12장 자료를 참조한다. CSS는 독립 예제 자산이며 기존 화면 연결이나 실제 CDN 무효화 시험은 아니다.

- deployment_lab.py SHA-256: 38a785a92be3c6ec62a0445b9393f034009d0cca601d105b2a942109c0be60a4
- test_deployment.py SHA-256: 9f05f412d0835ad8b5965fb698378ed4dee215a59d58239ccc55e9f117a1404f

## 실습 13.4 — 배포 절차와 외부 평가 준비 (실행 전 계획)

### A. 로컬 모의 서버 실행 예제(미실행)

승인된 격리 VM에서만 수행한다. Uvicorn은 ASGI(비동기 서버-앱 인터페이스) 실행 서버이다. 이번 컨테이너에서 uvicorn 0.48.0 설치 여부를 확인했지만 소켓 서버는 시작하지 않았다. 설치 필요 시 별도 승인된 가상환경에서 패키지 준비를 한다.

```bash
python - <<'PY'
from tempfile import TemporaryDirectory
from pathlib import Path
import uvicorn
from deployment_lab import create_deployment_lab
with TemporaryDirectory() as folder:
    app=create_deployment_lab(Path(folder)/'deployment-test.db')
    uvicorn.run(app,host='127.0.0.1',port=8766)
PY
```

다른 콘솔의 curl -i http://127.0.0.1:8766/health/live 및 /health/ready를 사용한다. 포트 충돌이면 기존 서비스를 종료하지 말고 중단한다. 종료는 Ctrl+C다. 실제 로컬 네트워크 통신은 이 장에서 미실시이며 예제 응답은 200을 기대한다.

### B. Docker 포장 예제(미실행, 외부 공개 금지)

아래는 기존 파일을 건드리지 않는 새 실습 폴더에서만 작성하는 예시이다. 공개 배포용 코드가 아니다. 이미지 태그는 이후 검증된 digest로 고정하고 의존성의 전이 버전/보안 상태를 확인해야 한다.

```bash
cat > Dockerfile <<'DOCKER'
FROM python:3.13-slim
WORKDIR /app
RUN pip install --no-cache-dir fastapi==0.128.2 httpx==0.28.1 pydantic==2.13.5 uvicorn==0.48.0
COPY chat_store.py auth.py context_provider.py async_provider.py integrated_app.py deployment_lab.py chat.html ./
RUN useradd --uid 10001 --create-home labuser
USER 10001
EXPOSE 8766
CMD ["python","-c","from tempfile import TemporaryDirectory; from pathlib import Path; import uvicorn; from deployment_lab import create_deployment_lab; t=TemporaryDirectory(); uvicorn.run(create_deployment_lab(Path(t.name)/'deployment-test.db'),host='0.0.0.0',port=8766)"]
DOCKER
cat > .dockerignore <<'IGNORE'
.env
.env.*
*.db
*.db-*
.git
.venv
__pycache__
IGNORE
```

Docker가 설치되고 이미지 다운로드/빌드 및 임시 실행이 승인된 경우에만 새 실습 폴더에서 다음 명령을 실행할 수 있다. 기존 서비스 이름과 충돌하면 중단한다.

```bash
docker build -t codyssey-chat-offline:lab .
docker run --rm --name codyssey-chat-offline-lab -p 127.0.0.1:8766:8766 codyssey-chat-offline:lab
```

컨테이너 내부 리슨은 0.0.0.0이지만 호스트 공개 포트는 127.0.0.1에만 바인딩한다. 모의 앱을 외부에 공개하지 않는다. Ctrl+C로 해당 컨테이너만 종료한다. DB는 임시 데이터이며 지속성이나 운영 배포를 검증하지 않는다. Docker 설치/빌드/실행은 이번 시험에서 미실시.

### C. 실제 배포 승인 및 외부 접속 확인표

| 확인 항목 | 현재 |
|---|---|
| 팀의 제공자·플랫폼·비용 승인 | 미확정 |
| 실제 운영 앱/AI 연결·환경 변수·권한 | NOT_VERIFIED |
| 운영 DB 저장·백업/복구·세션 공유 | NOT_VERIFIED |
| 이미지/VM 기동·상태 확인·로그 | NOT_VERIFIED |
| HTTPS 및 외부 네트워크 접속 URL | 미확보 |
| CDN 캐시/정적 자산 전환·OG/파비콘 | NOT_VERIFIED |
| 부하·p50/p95·오류율·롤백 | NOT_VERIFIED |

실제 배포를 승인받은 뒤 별도 외부 네트워크에서 해당 주소, 시간대, HTTP 상태, 화면, 본인 가상 계정 질문/응답/조회 및 요청 ID 증거를 기록한다. 실제 제공자 비용 및 민감정보 전송 정책을 먼저 확인한다. 모의 URL 또는 로컬 주소를 공식 외부 접속 성공으로 기록하지 않는다.

- [ ] 신규 7건 및 기존 8건 직접 재현
- [ ] E05~E09/E19/E20/E37/E45~E47 설명 및 근거 확보
- [ ] 실제 Docker/VM 배포 및 복구 조건, 외부 URL 확인
- [ ] 실제 환경·날짜·커밋·출력·사용자 숙달 NOT_VERIFIED
