# B7-1 로컬 통합 검증 · MISSION-NEXT-20261212-02

2026-12-12 13:53 KST에 B7-1 전용 브랜치의 제품을 검증했다. 검증한 제품 커밋은 `ef81d2cdc0f47e225933b72eaf93e3a118214556`이다. 환경은 Ubuntu 24.04.5 LTS, Python 3.12.3, SQLite 3.45.1, OpenSSL 3.0.13, FastAPI 0.128.2, HTTPX 0.28.1, Uvicorn 0.40.0, Playwright 1.58.0, Chromium 145.0.7632.6이었다.

## 실행과 결과

저장소 루트와 미션 가상환경에서 실행했다. `PLAYWRIGHT_BROWSERS_PATH`에는 이 작업에서 재사용한 Chromium 설치 경로를 지정했다.

```bash
timeout 60s env PLAYWRIGHT_BROWSERS_PATH=/tmp/b7-1-mission-20261212.MDoU55/browsers \
  B71_EVIDENCE_DIR=docs/evidence \
  /tmp/b7-1-mission-20261212.MDoU55/venv/bin/python \
  -W error::ResourceWarning -m unittest discover -s tests -v
```

```text
Chromium 145.0.7632.6 via Uvicorn IPv4 loopback
…
Ran 19 tests in 23.914s

OK
```

| 시험 | 기대와 실제 관측 | 결과 |
|---|---|---|
| 기존 API와 설정 시험 | 인증·인가, 사용자별 문맥과 저장, 동시 요청, DB 장애·복구, 요청 재사용의 기존 계약이 유지됐다. 잘못된 포트·자격 증명도 설정 단계에서 거부했다. [시험 코드](../../tests/test_app.py) | 13 PASS · 0 FAIL |
| Chromium 시연 | 시험 브라우저가 Uvicorn에 실제 루프백 HTTP로 연결했다. 가입·로그인·문맥·기록·로그아웃, 대기·오류 안내, 임시 응답 유실 후 중복 없는 재시도를 확인했다. [시험 코드](../../tests/test_browser.py) | 4 PASS · 0 FAIL |
| AI HTTPS 전송 | 모의 제공자까지 실제 TLS 연결을 맺었다. 상태 코드 200, 날짜 형식의 429, 기한 초과 504, 후속 200을 확인했고 정상 대화 2건만 저장됐다. 기본 클라이언트는 신뢰되지 않은 인증서를 502로 처리했고 저장된 대화는 0건이었다. [시험 코드](../../tests/test_live_transport.py) | 2 PASS · 0 FAIL |

HTTPS 시험의 제공자는 `127.0.0.1` 임시 포트에서만 응답했다. 성공 시험은 임시 인증서를 시험용 클라이언트에만 신뢰하도록 설정했다. 두 시험 모두 임시 SQLite와 테스트 계정·키를 사용했다. 실제 외부 AI 요청, 배포, 팀 기여, 학습자 직접 시연은 미검증이다.

## 실제 브라우저 캡처

[Chromium 375px 시연 화면](mission-next-20261212-02-browser.png)에는 모의 AI 답변 두 건, 두 번째 답변이 참조하는 직전 질문, 각 행의 시각, 문자열 그대로 표시된 태그 입력이 있다. 인증 정보와 운영 사용자 데이터는 노출되지 않았다.

```text
PNG SHA-256 551fc91755d1d46c3c3ef04c010f925ae0bc5e5bdf14d1e1dcfdd1d1b90abc50
```

## 요청과 운영 로그

HTTPS 시험에서 각 성공 요청은 `request_received → ai_call_start → ai_call_success → db_save_success → request_finished` 순으로 기록됐다. 429와 504 요청은 `ai_call_failure` 이후 종료됐고 실패한 질문이 저장되지 않았다. 시험에서 각 이벤트의 요청 ID를 HTTP 응답의 `X-Request-ID`와 대조했고, 실패 이벤트의 `elapsed_ms`가 기록됨을 확인했다.

브라우저 시험의 즉시 실패 모의 응답에서 관측한 이벤트 한 건이다.

```json
{"time":"2026-12-12T04:53:37.423+00:00","request_id":"6f3c411f2062431cbb4df106c9af0cbf","event":"ai_call_failure","user_id":5,"code":"AI_TIMEOUT","elapsed_ms":0.21}
```

## 평가 ID별 새 근거

| 평가 ID | 상태 | 관측 근거 |
|---|---|---|
| B7-1-E01 | PASS (로컬) | Chromium에서 계정 생성 후 같은 화면의 질문과 응답을 확인했다. |
| B7-1-E02 | PASS (로컬) | 화면에 직전 질문을 참조하는 답변과 저장된 내 기록을 표시했다. |
| B7-1-E10 | PASS (모의) | HTTPS 연결 장애를 502로 안내했고 실패한 대화가 남지 않았다. |
| B7-1-E11 | PASS (모의) | 숫자 형식 회귀와 HTTPS 날짜 형식의 429 응답을 확인했다. 날짜는 초 단위로 전달됐다. |
| B7-1-E12 | PASS (모의) | 1초 기한의 HTTPS 요청에서 더 늦는 응답은 504였고 후속 질문은 200이었다. |
| B7-1-E13 | PASS (모의) | 성공 2회·실패 2회로 제공자 수신도 4회였다. 자동 재호출과 실패 행은 없었다. |
| B7-1-E14 | PASS (모의) | 설정한 HTTPS 경로·모델·서버 인증 헤더가 로컬 제공자에 전달됐다. 실제 제공자 연동은 미검증이다. |
| B7-1-E15 | PASS (로컬) | 429·504를 요청 ID로 추적했다. 이후 정상 저장을 확인했다. |
| B7-1-E16 | PASS (로컬) | JSON 로그에서 성공·실패의 이벤트 순서와 요청 ID를 확인했다. |
| B7-1-E17 | PASS (로컬) | 실패 이벤트에 오류 코드와 경과 시간이 있었고 시험용 AI 키는 로그와 응답에 없었다. |
| B7-1-E21 | PASS (로컬) | 미인증 요청은 401이었고 HTTPS 제공자에 전달되지 않았다. 세션·인가 회귀를 통과했다. |
| B7-1-E23 | PASS (로컬) | 입력 검증 회귀를 통과했고 Chromium에 태그 문자열이 텍스트로 표시됐다. |
| B7-1-E25 | PASS (로컬) | 대기 중 안내와 전송 버튼 비활성화를 Chromium에서 재검증했다. |
| B7-1-E26 | PASS (로컬) | 504 안내의 화면 요청 ID를 HTTP 응답 헤더와 대조했다. |
| B7-1-E27 | PASS (로컬) | 응답 유실 뒤 연결 안내와 입력 보존을 재검증했다. |
| B7-1-E28 | PASS (로컬) | 같은 제출 ID의 재시도에서 AI 호출과 저장 행이 각각 한 건이었다. |
| B7-1-E29 | PASS (로컬) | 375px 화면에서 가로 넘침과 포커스 이동을 점검했다. |
| B7-1-E30 | PASS (로컬) | 로그인, 질문, 후속 답변, 내 기록 조회를 같은 화면에서 확인했다. |
| B7-1-E36 | PASS (로컬) | Tab·Shift+Tab과 Enter를 사용한 이동·로그아웃을 재검증했다. |
| B7-1-E41 | PASS (로컬) | 실제 HTTP 전송을 사용해도 인증·문맥·저장과 어댑터의 책임 경계가 유지됐다. |
| B7-1-E42 | PASS (로컬) | 기록 새로고침과 응답 유실 재시도 중 AI 중복 호출이 발생하지 않았다. |
| B7-1-E43 | PASS (모의) | 정상 첫 대화가 HTTPS 후속 요청의 문맥에 포함됐다. 실제 모델 품질은 미검증이다. |
| B7-1-E46 | PASS (로컬) | 브라우저에서 화면과 저장을, HTTPS 시험에서 서버·제공자 전송 흐름을 각각 확인했다. |
| B7-1-E47 | PASS (로컬) | JSON 이벤트와 DB 기록의 UTC, 브라우저의 시각 표시를 재확인했다. |

기존 47개 항목의 전체 상태와 필수 시험 판정은 [진행 기록](../progress.md#mission-next-20261212-02) 및 [추적표](../evaluation/traceability.md)에 있다.
