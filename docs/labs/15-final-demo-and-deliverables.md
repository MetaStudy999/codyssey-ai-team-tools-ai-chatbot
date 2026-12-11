# B7-1 제15장 실습. 최종 통합 시연과 제출 자료

> Python 3.13.5, FastAPI 0.128.2, HTTPX 0.28.1, Pydantic 2.13.5, Playwright 1.57.0, Chromium 144.0.7559.96. 오프라인 브라우저 시연 8/8 + 기존 회귀 23/23 PASS. 실제 외부 네트워크·AI·협업·최종 인수 NOT_VERIFIED.

[교안](../chapters/15-final-demo-and-deliverables.md) · [평가 안내](../evaluation/EVALUATION_GUIDE.md)

## 실습 15.1 — 독립 환경 및 이전 코드 준비

새 임시 폴더를 사용한다. [제12장 실습](12-integration-and-quality-verification.md)의 chat_store.py, auth.py, context_provider.py, async_provider.py, chat.html, integrated_app.py, test_integrated.py, [제13장 실습](13-deployment-and-operational-scaling.md)의 deployment_lab.py, test_deployment.py, [제14장 실습](14-team-collaboration-and-technical-documentation.md)의 evidence_check.py, test_evidence_check.py를 그대로 작성한다. 해당 실습의 파일 생성 블록을 참조한다. 기존 운영 파일·DB·API 키를 사용하지 않는다.

```bash
python3 --version
python3 -c 'import fastapi,httpx,pydantic; print(fastapi.__version__,httpx.__version__,pydantic.__version__)'
chromium --version
python3 -c 'import importlib.metadata as m; print(m.version("playwright"))'
```

시험에는 위 버전의 기존 설치 환경을 사용했다. 설치 및 브라우저 실행이 허용된 별도 환경을 사용하고 실패하면 중단한다. Chromium의 실제 경로 /usr/bin/chromium 및 --no-sandbox는 이번 격리 컨테이너의 시험 조건이다. 일반 사용자/운영 브라우저의 보안 정책을 해제하지 않는다. 다른 환경에서 지원되는 샌드박스를 사용한다. 네트워크 소켓 서버를 시작하거나 기존 정책을 우회하지 않는다.

## 실습 15.2 — 마지막 오프라인 브라우저 시연

```bash
cat > test_final_demo.py <<'PY'
import asyncio
import json
import logging
import sqlite3
from contextlib import closing
from pathlib import Path
from tempfile import TemporaryDirectory

import httpx
from fastapi.testclient import TestClient
from playwright.sync_api import sync_playwright, expect
from integrated_app import create_app
from evidence_check import check_database


class Capture(logging.Handler):
    def __init__(self):
        super().__init__()
        self.rows = []

    def emit(self, record):
        self.rows.append(json.loads(record.getMessage()))


def run_demo():
    calls, responses = [], []
    capture = Capture()
    logger = logging.getLogger('chapter15.demo')
    logger.setLevel(logging.INFO)
    logger.addHandler(capture)

    async def provider(request):
        body = json.loads(request.content)
        calls.append(body)
        question = body['messages'][-1]['content']
        if question == 'timeout-demo':
            raise httpx.ReadTimeout('fixture timeout', request=request)
        if question == 'slow-demo':
            await asyncio.sleep(0.7)
        return httpx.Response(200, json={'choices': [
            {'message': {'content': 'DEMO: ' + question}}]})

    try:
        with TemporaryDirectory() as work:
            path = Path(work) / 'demo.db'
            with TestClient(create_app(str(path), httpx.MockTransport(provider), logger)) as client:
                response = client.get('/')
                assert response.status_code == 200
                assert response.headers['cache-control'] == 'no-store'

                def bridge(route, options):
                    r = client.request(options['method'], route, headers=options['headers'],
                                       content=options.get('body'))
                    data = r.json()
                    if route == '/api/chat':
                        responses.append((r.status_code, data.get('request_id')))
                    return {'status': r.status_code, 'data': data}

                with sync_playwright() as p:
                    browser = p.chromium.launch(executable_path='/usr/bin/chromium', args=['--no-sandbox'])
                    try:
                        page = browser.new_page(viewport={'width': 375, 'height': 800})
                        page.expose_function('localBridge', bridge)
                        shim = "<script>window.pendingStates=[];window.fetch=async(p,o)=>{if(p==='/api/chat')pendingStates.push([document.getElementById('status').textContent,document.getElementById('send').disabled]);const r=await localBridge(p,o);return {ok:r.status>=200&&r.status<300,status:r.status,json:async()=>r.data};};</script>"
                        page.set_content(response.text.replace('<head>', '<head>'+shim, 1))
                        expect(page.locator('#chat')).to_be_hidden()
                        assert client.post('/api/chat', json={'question':'unauthenticated'}).status_code == 401
                        assert not calls
                        print('PASS unauthenticated UI and server')

                        page.keyboard.press('Tab')
                        expect(page.locator('#name')).to_be_focused()
                        assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
                        print('PASS initial keyboard focus and mobile width')

                        def login(name):
                            page.locator('#name').fill(name)
                            page.locator('#password').fill('demo-password-only')
                            page.locator('#register').click()
                            expect(page.locator('#status')).to_contain_text('가입 완료')
                            page.locator('#password').fill('demo-password-only')
                            page.get_by_role('button', name='로그인', exact=True).click()
                            expect(page.locator('#status')).to_have_text('로그인 완료')
                            expect(page.locator('#chat')).to_be_visible()

                        login('Alice')
                        expect(page.locator('#question')).to_be_focused()
                        print('PASS registration and login')

                        page.locator('#question').fill('slow-demo')
                        page.locator('#send').click()
                        expect(page.locator('#history')).to_contain_text('DEMO: slow-demo')
                        expect(page.locator('#send')).to_be_enabled()
                        assert len(calls) == 1
                        assert page.evaluate('window.pendingStates[0]') == ['답변을 기다리는 중입니다.', True]
                        print('PASS pending state and saved response')

                        page.locator('#question').fill('follow-demo')
                        page.locator('#send').click()
                        expect(page.locator('#history')).to_contain_text('DEMO: follow-demo')
                        expect(page.locator('#send')).to_be_enabled()
                        assert 'slow-demo' in str(calls[-1]['messages'][:-1])
                        n = len(calls)
                        page.locator('#refresh').click()
                        expect(page.locator('#status')).to_have_text('기록을 확인했습니다.')
                        expect(page.locator('#send')).to_be_enabled()
                        assert len(calls) == n
                        print('PASS context and no extra AI call on refresh')

                        page.locator('#question').fill('timeout-demo')
                        page.locator('#send').click()
                        expect(page.locator('#status')).to_contain_text('응답을 확인하지 못했습니다')
                        expect(page.locator('#question')).to_have_value('timeout-demo')
                        expect(page.locator('#send')).to_be_enabled()
                        assert responses[-1][0] == 504
                        expect(page.locator('#history li')).to_have_count(2)
                        print('PASS timeout feedback and no failed chat saved')

                        page.locator('#logout').click()
                        login('Bob')
                        expect(page.locator('#history')).to_be_empty()
                        page.locator('#question').fill('bob-demo')
                        page.locator('#send').click()
                        expect(page.locator('#history')).to_contain_text('DEMO: bob-demo')
                        expect(page.locator('#send')).to_be_enabled()
                        assert 'slow-demo' not in str(calls[-1])
                        assert 'follow-demo' not in str(calls[-1])
                        print('PASS separate user UI and context')

                        with closing(sqlite3.connect(path.as_uri()+'?mode=ro', uri=True)) as db:
                            users = dict(db.execute('SELECT name,id FROM users'))
                        assert check_database(path, users['Alice'])['test_user_chat_count'] == 2
                        assert check_database(path, users['Bob'])['test_user_chat_count'] == 1
                        for status, rid in responses:
                            events = [x['event'] for x in capture.rows if x['request_id'] == rid]
                            expected = ['request_received','ai_call_start']
                            expected += ['ai_call_success','db_save_success'] if status == 200 else ['ai_call_failure']
                            assert events == expected + ['request_finished']
                        assert len(responses) == 4 and len(calls) == 4
                        print('PASS read-only DB counts and correlated event trace')
                    finally:
                        browser.close()
    finally:
        logger.removeHandler(capture)


if __name__ == '__main__':
    run_demo()
PY
python3 test_final_demo.py
python3 -W error::ResourceWarning -m unittest -v test_evidence_check test_deployment test_integrated
sha256sum test_final_demo.py
```

TestClient로 실제 FastAPI 앱을 실행하고 page.set_content에 HTML을 넣는다. 시험 전용 shim(연결 보조 코드)으로 fetch를 메모리상의 HTTP 호출에 연결한다. 실제 브라우저 네트워크 통신은 아니다. 외부 제공자는 MockTransport로 모의 응답한다. Capture는 요청 ID별 로그를 메모리에 수집한다. 실제 사용자 정보는 사용하지 않는다. 새 DB는 자동으로 생성되는 임시 폴더에만 저장되고 종료 후 정리된다.

실제 시험 결과(2026-12-12 KST):

```text
PASS unauthenticated UI and server
PASS initial keyboard focus and mobile width
PASS registration and login
PASS pending state and saved response
PASS context and no extra AI call on refresh
PASS timeout feedback and no failed chat saved
PASS separate user UI and context
PASS read-only DB counts and correlated event trace
```

기존 회귀 시험 실제 출력: Ran 23 tests in 0.908s / OK. 합계 31/31 PASS. 신규 8개는 단일 연속 시연의 체크 지점이며 8개 독립 unittest가 아니다. 이전 시험과 중복 기능이 있으므로 31개가 서로 다른 공식 평가항목을 의미하지 않는다. 0.908초는 회귀 시험 전체 시간이며 실제 서비스 응답 시간이 아니다.

시험 중 처음에는 응답 대기 표시와 버튼 비활성 상태를 별도 확인하는 방식이 응답 종료와 경쟁하여 실패했다. 제품 코드를 변경하지 않고 shim에서 fetch 시작 순간 두 상태를 동시에 기록해 재시험했고 통과했다. 이 검증은 시작 순간 비활성 상태와 응답 후 활성 상태를 확인하며 전체 대기 시간 동안 모든 입력 차단을 입증하지 않는다.

- test_final_demo.py SHA-256: 4f65fcc174e6fc636c598a5d92107378849807a93b4cdee7132e9eb07c290a54
- 의존 및 회귀 파일은 제12~14장의 지문과 동일한 파일을 사용했다.

실제 임시 DB에서 Alice 2건, Bob 1건, 실패 질문 미저장을 확인했다. 모의 AI 호출 총 4회(성공 3·타임아웃 1), 기록 새로고침 추가 호출 0회, 비로그인 AI 호출 0회. 모든 4개 질문 응답의 요청 ID별 이벤트를 확인했다. 사용자별 문맥 시험은 입력에 이전 질문이 들어가는지 확인한 것이며 실제 AI 모델의 답변 품질 시험은 아니다. 최초 Tab·375px 폭은 전체 웹 접근성 검증이 아니다. UI 로그아웃은 여전히 화면 토큰 제거에 한정된다.

## 실습 15.3 — 공식 제출물과 실제 외부 시연 준비

실제 배포와 외부 접속은 이번 작업에서 하지 않았다. 다음 양식은 예상 계획이며 실제 값을 확보한 후에만 기록한다.

| 항목 | 기록 상태 |
|---|---|
| GitHub 저장소 | 링크 확인 |
| 제품 실행 진입점·README·환경 변수 실제 적용 | 미검증 |
| 외부 접속 URL·시각·HTTP 상태 | 미확보 |
| 가입/로그인/질문/실제 AI 응답/본인 이력 화면 | 모의 시연만 검증 |
| 실제 장애 안내 및 로그/DB 근거 | 임시 SQLite 및 모의 시험만 확인 |
| 개인별 작업·의미 있는 커밋 10회 이상·PR 병합 | 제14장 기준 미입증 |
| 보안·비밀관리·백업/복구·운영 상태 | 미검증 |
| 실제 사용자 직접 시연 및 제출 | 미실시 |

평가 환경에서 실제 URL과 가상 사용자 계정을 준비하고, 제13장 배포 체크리스트를 먼저 확인한다. 제14장 팀 기여 표에 실제 검토된 근거만 채운다. 실제 외부 AI 호출은 승인된 비용과 환경에서만 수행한다. API/DB 확인 방법은 제12·14장 참조. 실패 시 운영 서비스를 임의로 종료하지 않고 요청 ID 및 로그로 원인을 추적한다.

## 실습 15.4 — E46 설명·포트폴리오 및 종료 체크

- [ ] E46 흐름 그림으로 질문부터 인증·문맥·AI·저장·응답·오류·로그까지 설명
- [ ] 실제 환경·버전·Git 커밋·날짜·요청 ID·시험 결과를 동일 실행 근거로 연결
- [ ] 47개 기존 평가 문항의 답변/설명/근거/직접 재현을 점검
- [ ] 실제 제품 코드 및 기술 문서, 외부 URL, 팀 기여·PR, DB 확인 가이드 확보
- [ ] 포트폴리오 공개 권한 및 민감정보 제거 확인
- [ ] 사용자 직접 설명·시연 및 평가 인수 기록

제15장까지 교안 작성은 완료. 실제 제품 배치·외부 배포·팀 협업·사용자 숙달·최종 제출/평가: NOT_VERIFIED. 추가 장을 작성하지 않는다.
