# B7-1 MCP 직접 실행 및 평가 근거 보강 — 2026-12-13 KST

이 문서는 기존 [공식 평가 원문](../../docs/evaluation/criteria.md), [인수 준비 기록](B71-release-readiness.md), [실행 계획](../../PLANS.md)을 보완하는 증거이다. 확정 15장·47문항·역할 11개·엔지니어링 20개·원장 작업 수와 기존 평가 상태를 변경하지 않는다. 제품 배포 및 독립 인수 승인이 아니다.

## 1. 제품 후보와 시험 범위

- [PR #26](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/pull/26) 초안, 미병합. 이전 기준 `8b94f577692b88945876efee892c9e6db51825b3`; 최신 제품 `bcbb6f3ea38fedbaae96af018c4de5b4ff347f9f`.
- 이전 후보의 WSL2 Ubuntu MCP 실제 회귀 79/79(제품 67 + 추가 12), 실패/오류/건너뜀 0, 76.230초. 모의 AI, 합성 DB, 실제 Uvicorn 내부 연결 및 Chromium 145.0.7632.6. Docker 오프라인 시험 빌드·상태·재시작·시험 DB 복원, 실제 서버 기동·정지, 역할별 PC/모바일 6개 캡처 완료.
- 최신 후보는 이전 후보에서 `chatbot/web/business.css`에 16줄만 추가. 점주·관리자 모바일 제목 줄바꿈 및 관리자 계정 표시 보완. 실제 모바일 2/2 재시험 통과; CSS/JS 로딩, 로그인/로그아웃, 역할별 접근 제어, 세션 폐기 확인.
- [최신 후보 CI 49047174176](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/actions/runs/49047174176): regression (기존 53개/추가 14개 단계 success), harness, container, dependencies 4/4 success. [로그 및 캡처](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/actions/runs/49047174176/artifacts/16648110562), [보안 검사 산출물](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/actions/runs/49047174176/artifacts/16647269890). 산출물 메타데이터 조회 완료, 내용 자체를 이번에 재다운로드하지 않았다. 만료 예정 2026-12-27 UTC.
- 새 평가 시험은 최신 CSS가 반영된 별도 시험 복사본에서 수행했다. 이전 79개·최신 CI 67개·새 평가 4개는 서로 다른 실행 범위이며 합산하여 최신 전체 회귀 수로 표시하지 않는다.
- 독립 검토, 실제 외부 AI, 운영 부하, 실제 운영 DB 복원, 최종 디자인 승인, 최신 외부 배포, 실제 학습자 구술은 미완료. Codex 및 유료 API 호출 0회. 시험용 데이터만 사용.

## 2. 새 평가 시험 4/4 PASS

시험 방법: FastAPI TestClient, 실제 임시 SQLite, HTTPX MockTransport(합성 제공자 대기 50ms), Python 3.12 환경. 가입·로그인은 동시 요청 측정 전에 수행했다. 실제 외부 네트워크와 모델은 사용하지 않았다.

| 동시 사용자 | 요청 성공 | 전체 묶음 경과(ms) | 최대 개별 요청(ms) | 초당 처리 건수 |
|---:|---:|---:|---:|---:|
| 1 | 1/1 | 61.1 | 60.0 | 16.36 |
| 4 | 4/4 | 83.5 | 76.5 | 47.90 |
| 8 | 8/8 | 153.5 | 152.3 | 52.13 |

개별 사용자별 대화 수가 예상과 일치했다. 표는 단일 소규모 측정의 결과이며 운영 최대 처리량, SLA 또는 CPU/네트워크 병목의 확정 증거가 아니다.

| 시험 | 실제 결과 | 관련 평가 |
|---|---|---|
| 서로 다른 사용자 동시 요청 | 13/13 HTTP 200, 사용자별 기록 일치 | E05/E06 |
| SQLite 쓰기 잠금 장애 주입 | 2068.4ms 후 HTTP 503 DB_UNAVAILABLE, 저장 실패 로그; 잠금 해제 후 같은 제출 ID 재시도, 저장 1건 | E19/E20 |
| HTML/CSS/JS 캐시 정책 | 9/9 HTTP 200 및 Cache-Control: no-store | E08/E09 |
| 쿠키와 Bearer 인증 구분 | 유효 토큰을 쿠키에만 넣으면 401, 잘못된 Bearer 401, 정상 Bearer 200 | E21/E24 |

실행 결과: Ran 4 tests in 4.783s, OK. 기존 Starlette/httpx 사용 중단 예정 경고가 남아 있으며 이번 범위에서 의존성 버전을 바꾸지 않았다.

## 3. 공식 47문항 상태와 남은 18문항

기존 29개 로컬·모의 PASS / 18개 NOT_VERIFIED를 유지한다. 새 근거를 공식 합격 또는 사용자 구술 완료로 바꾸지 않는다.

| 기존 미검증 ID | 확보한 근거/답변 방향 | 남은 인수 조건 |
|---|---|---|
| E03 | Python/FastAPI, 입력 검증·비동기·SQLite 단순성 | 사용자가 실제 코드 기준 선택 이유 설명 |
| E04 | Flask/Django 등 대안, PostgreSQL 등 서버형 DB와 비교 | 선택·대안·한계를 구술 |
| E05 | 1·4·8명 각 100% 소규모 동시 처리 | 실제 배포 환경 부하 및 목표 사용자 수 |
| E06 | 동시 처리 실측, SQLite 쓰기 직렬화 및 모의 AI 지연 | 운영 CPU/DB/AI 지연별 병목 측정 |
| E07 | 단일 워커·SQLite에서 서버형 DB, 공유 세션/동시 제어로 전환하는 설계 | 확장 구조 설명, 필요한 경우 별도 승인 시험; 미구현을 구현으로 표시하지 않음 |
| E09 | 9개 화면 자원 no-store | 최신 외부 배포 뒤 오래된 브라우저/프록시 캐시 재현 |
| E19 | SQLite 쓰기 경합 503 및 복구 재현 | 디스크 부족·운영 장애 등 다른 원인은 분리하여 설명/검증 |
| E24 | 쿠키 인증 미사용 및 잘못된 Bearer 차단 실측 | 쿠키 미사용 설계와 토큰 탈취/폐기 대응 설명; 서명 쿠키 위변조 검증으로 오인 금지 |
| E31 | UI는 화면·조작 요소, UX는 이용 전 과정의 경험 | 고객·점주 실제 화면으로 구술 |
| E32 | await는 대기 중 이벤트 루프에 제어권을 양보할 수 있음 | provider.py 코드로 설명 |
| E33 | 외부 응답 대기와 다른 사용자 처리, 동기 DB 작업의 스레드풀 분리 | 코드·동시 시험 근거 설명 |
| E34 | 이벤트 루프는 준비된 비동기 작업을 스케줄링 | 블로킹 작업과 비교 구술 |
| E35 | 실제 반응형 6개 캡처와 기존 키보드 시험 | 전체 웹 접근성 감사; WCAG 준수 주장 전 검증 |
| E38 | 한국어 UI, 모델의 사용자 언어 응답 지침 | 실제 모델 언어 품질 및 다국어 UI 지원 범위 확인; 완전한 번역 UI 미입증 |
| E39 | 역할별 화면 파일과 app/store/auth/provider/business 분리 | 독립 개발자 코드 이해 검토 |
| E40 | 교안·실습 15장, README, 제품 테스트, PR 이력 | 신규 작업자 독립 재현; 팀원별 실제 기여 증명 |
| E44 | 기존 실제 AI L01~L08 평가 계획 및 모의 문맥/경계 시험 | 승인된 모델·비용·호출 수로 실제 응답 정확성/보안 측정 |
| E45 | 실제 Docker 빌드·비루트 설정·재시작·볼륨 유지 | VM은 별도 게스트 OS/커널, 컨테이너는 호스트 커널을 공유한다는 차이와 현재 선택 근거 구술 |

전체 평가 문항의 ID·문구는 [기존 추적표](../../docs/evaluation/traceability.md)를 기준으로 한다. 나머지 29개 문항은 기존 제품 근거와 최신 CI로 보강하되 공식 평가 완료로 간주하지 않는다.

## 4. 다음 실행 및 인수

- ChatGPT: 최신 후보의 기술 근거/평가 답변 정리, 웹 접근성의 실제 추가 검사, 승인 디자인 비교, 발표 시연 자료 갱신. 기존 범위 안에서만 진행.
- 사용자: 기존 승인 디자인의 실제 화면 최종 수락 여부 확인, 실제 AI 모델/금액/호출 범위 승인, 본인 구술 및 실제 팀 기여 자료 확인, 운영 배포 승인.
- 운영 백업·복원과 독립 검토의 기존 관문을 유지한다. 본 시험은 ChatGPT가 직접 수행한 자체 QA이며 독립 Codex Cloud 검증으로 표시하지 않는다. 배포 브랜치 병합 금지 조건 유지.

## 5. 추가 시험 재현 소스

아래 소스는 시험 복사본에 저장하여 실제 실행한 파일이다. SHA-256 `62e48e3f932a944c0ee046b5ca146550ecbe64b68cc705db29180de3ce0c83ea`. 제품 가상환경에서 `tests/test_mcp_evaluation.py`로 저장한 뒤 `python -m unittest discover -s tests -p test_mcp_evaluation.py -v`로 실행한다. 가상 시험 데이터만 사용한다.

```python
"""B7-1 scoped evaluation probes; synthetic DB and mock transport only."""
import asyncio
import json
import sqlite3
import tempfile
import unittest
import uuid
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from time import perf_counter

import httpx
from fastapi.testclient import TestClient

from chatbot.app import create_app
from chatbot.provider import mock_response
from chatbot.settings import Settings

class EvaluationProbes(unittest.TestCase):
    def setUp(self):
        root = self.enterContext(tempfile.TemporaryDirectory())
        self.path = Path(root) / "eval.sqlite3"
        async def provider(request):
            await asyncio.sleep(0.05)
            return mock_response(request)
        self.client = self.enterContext(TestClient(create_app(
            Settings(self.path, deadline=3),
            transport=httpx.MockTransport(provider))))
        self.tokens = []

    def user(self, idx):
        data = {"name": "eval-fixture-" + str(idx), "password": "synthetic-eval-password"}
        self.assertEqual(self.client.post("/api/auth/register", json=data).status_code, 201)
        r = self.client.post("/api/auth/login", json=data)
        self.assertEqual(r.status_code, 200)
        return {"Authorization": "Bearer " + r.json()["access_token"]}

    def test_01_distinct_users_bounded_concurrency(self):
        headers = [self.user(i) for i in range(8)]
        expected = [0] * 8
        for n in (1, 4, 8):
            def send(i):
                start = perf_counter()
                r = self.client.post("/api/chat", headers=headers[i], json={
                    "question": "synthetic-" + str(n) + "-" + str(i),
                    "submission_id": str(uuid.uuid4())})
                return r.status_code, (perf_counter()-start)*1000
            start = perf_counter()
            with ThreadPoolExecutor(max_workers=n) as pool:
                rows = list(pool.map(send, range(n)))
            elapsed = perf_counter()-start
            self.assertEqual([r[0] for r in rows], [200]*n)
            for i in range(n):
                expected[i] += 1
            print("E05_E06", json.dumps({
                "users": n, "success": n, "elapsed_ms": round(elapsed*1000, 1),
                "max_request_ms": round(max(r[1] for r in rows), 1),
                "requests_per_second": round(n/elapsed, 2),
                "mock_provider_delay_ms": 50}), flush=True)
        for i in range(8):
            r = self.client.get("/api/me/chats", headers=headers[i])
            self.assertEqual(r.status_code, 200)
            self.assertEqual(len(r.json()), expected[i])

    def test_02_sqlite_write_contention_and_recovery(self):
        header = self.user(1)
        body = {"question": "synthetic-lock-recovery", "submission_id": str(uuid.uuid4())}
        lock = sqlite3.connect(self.path)
        try:
            lock.execute("BEGIN IMMEDIATE")
            start = perf_counter()
            r = self.client.post("/api/chat", headers=header, json=body)
            elapsed = (perf_counter()-start)*1000
            self.assertEqual(r.status_code, 503)
            self.assertEqual(r.json()["detail"], "DB_UNAVAILABLE")
            print("E19", json.dumps({"locked_write_status":r.status_code,
                  "elapsed_ms":round(elapsed,1)}), flush=True)
        finally:
            lock.rollback()
            lock.close()
        self.assertEqual(self.client.get("/api/me/chats", headers=header).json(), [])
        r = self.client.post("/api/chat", headers=header, json=body)
        self.assertEqual(r.status_code, 200)
        self.assertEqual(len(self.client.get("/api/me/chats", headers=header).json()),1)
        print("E19 recovery=PASS stored_rows=1", flush=True)

    def test_03_cache_headers_on_all_product_assets(self):
        paths = ("/", "/chat.css", "/chat.js", "/owner.css", "/owner.js",
                 "/system-admin.css", "/system-admin.js", "/business.css", "/business.js")
        for path in paths:
            r = self.client.get(path)
            self.assertEqual(r.status_code, 200, path)
            self.assertEqual(r.headers.get("cache-control"), "no-store", path)
        print("E09 local_no_store=9/9 external_cache_invalidation=NOT_TESTED", flush=True)

    def test_04_cookie_does_not_grant_bearer_authentication(self):
        header = self.user(1)
        token = header["Authorization"].split(" ", 1)[1]
        r = self.client.get("/api/me", headers={"Cookie":"access_token="+token})
        self.assertEqual(r.status_code, 401)
        r = self.client.get("/api/me", headers={"Authorization":"Bearer invalid-fixture"})
        self.assertEqual(r.status_code, 401)
        r = self.client.get("/api/me", headers=header)
        self.assertEqual(r.status_code, 200)
        print("E24 cookie_only=401 invalid_bearer=401 valid_bearer=200; no cookie authentication", flush=True)

if __name__ == "__main__":
    unittest.main(verbosity=2)
```
