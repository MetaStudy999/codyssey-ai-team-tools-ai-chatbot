# 미션 B7-1 평가 화면 22문항 대응 및 재검증

기준: 사용자가 제공한 평가 화면 사진의 22개 체크박스(보너스 별도). EV01~EV22는 이번 점검용 번호이며 기존 공식 원문·47개 내부 추적표·15장 학습 목차와 별도이다. 공식 채점 결과 또는 점수 보장 아님.

## 운영 기준과 근거

- 2026-12-17 KST 운영/제품 기준 SHA: 0b4b8f21f913eaa47f78d937f65823e8d57fda25. [제품 브랜치](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/tree/mission/b7-1-dev-20261212-01), [실제 서비스](https://b7-1-chatbot-staging.up.railway.app/), [Railway 프로젝트](https://railway.com/project/c18789b4-7e45-434a-9c65-904676872877).
- 배포 8f22ee0d-5991-40dd-bcf7-da1f105ac7ef SUCCESS, 1/1 online, /healthz ok 및 /readyz ready 관측. /readyz는 DB 읽기만 검증한다. 실제 데이터 전체 내용 검사나 AI 성공을 의미하지 않는다.
- 기준 [PR #39](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/pull/39), [원본 CI](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/actions/runs/49578141507): 10/10 CI, 137/137 회귀, 37/37 하네스, 27/27 지침, 602/602 격리 mock 부하 요청. 이전 릴리스의 독립 검증은 1회 사용자 생략 승인으로 PASS가 아니다.
- 2026-12-12 실제 웹 질문 요청에서 request_received → ai_call_start → ai_call_success (~1.97s) → db_save_success → HTTP 200을 원본 Railway 로그에서 읽기 확인. [진행 기록](../progress.md#mission-live-web-closeout-20261212). 12월 13일 [실제 웹 모의 상담과 격리](../evidence/b71-live-web-review-20261213.md) 확인. 최신 운영의 활성 AI 모드/호출 한도/인증된 고객 실응답은 별도 확인 필요.
- 현재 개선 후보의 시험과 독립 검증은 기준 시험과 구분한다. [경로·승인·검증 원장](../../harness/records/B71-EV22-20261217.md).

## 22개 항목 기준 상태 및 근거

충족 19, 부분 충족 3은 2026-12-17 읽기 전용 점검 당시 코드와 관련 실행 증거를 근거로 한 자체 분류이다. 후보의 변경 후 재검증 전에는 기존 결과를 후보 PASS로 전환하지 않는다.

| 번호 | 평가 화면 문항 | 기준 자체 판정 | 실제 구현/시험/시연 위치 |
|---|---|---|---|
| EV01 | 웹 UI에서 질문 입력이 가능하고, 응답이 화면에 출력된다 | 충족 | src/frontend/chat.html·chat.js, test_browser.py |
| EV02 | 질문 입력 → 서버 처리 → AI API 호출 → 응답 출력 흐름이 끊김 없이 동작한다 | 부분 충족 | app.py /api/chat, provider.py, 과거 실제 성공 로그. 최신 후보 실제 AI 2회 이내 시연 필요 |
| EV03 | 사용자 질문/AI 응답이 DB에 저장된다(최소: 사용자/시간/질문/응답 추적 가능) | 충족 | store.py chats/ChatStore.save, test_app.py |
| EV04 | 사용자 기준으로 대화 로그 조회/추적이 가능하다(내 로그 화면/조회 API/관리자 조회/제공 스크립트 중 1개 이상) | 충족 | GET /api/me/chats, ChatStore.list_for_user, 격리 시험 |
| EV05 | AI API 실패/타임아웃 상황에서 서비스가 비정상 종료되지 않는다 | 충족 | provider.py AsyncProvider, test_live_transport.py, test_app.py |
| EV06 | 오류 발생 시 사용자에게 오류 안내(메시지/상태코드 등)가 제공된다 | 충족 | app.py error·ProviderError 매핑, chat.js showError |
| EV07 | 사용자 입력 검증(빈 입력/길이 제한 등) 로직이 최소 1개 이상 존재한다 | 충족 | Question 1~2000자와 trim, INVALID_INPUT |
| EV08 | FastAPI 프로젝트 구조가 역할 단위로 구분되어 있다(예: router/api, service, model/schema 등) | 충족 | src/backend/chatbot·src/frontend, store/auth/provider |
| EV09 | API 라우트가 목적에 맞게 분리되어 있다(예: auth, chat, logs 등) | 충족 | /api/auth, /api/chat, /api/me, /api/admin |
| EV10 | 요청/응답 스키마를 사용하거나, 입력/출력 형식을 일관되게 관리한다 | 충족 | Pydantic, OpenAPI, 공통 error 계약 |
| EV11 | 인증 처리 로직이 코드 상에서 분리/재사용 가능하게 구성되어 있다(예: dependency, middleware 등) | 충족 | auth.py, browser_sessions.py, record_request |
| EV12 | DB 접근 로직이 라우터에 과도하게 섞이지 않고 분리되어 있다(모델/CRUD/리포지토리 등 형태 자유) | 부분 충족 → 개선 후보 | 미션 제품은 ChatStore 보유. 후보 repositories.py로 라우트의 조회/저장 SQL 분리; 새 AST/롤백/격리/OpenAPI 비교 시험 대기 |
| EV13 | 민감정보(API 키 등)가 코드에 하드코딩되어 있지 않다(환경 변수 기반) | 충족 | settings.py 및 Railway 변수명, 현재 파일 기준(전체 Git 이력 비밀 검사 별도) |
| EV14 | .env 예시 제공 및 .gitignore 적용으로 민감정보가 저장소에 노출되지 않는다 | 충족 | .env.example, .gitignore 및 현재 파일 목록 |
| EV15 | PR 기반 머지 기록이 존재하고, 작업 브랜치 흐름이 확인된다 | 충족 | 실제 PR #26, #37, #39 및 병합 SHA |
| EV16 | REST 관점에서 API가 목적에 맞는 엔드포인트/메서드로 설계되어 있다(일관성/예측 가능성) | 충족 | GET/POST/PUT/PATCH, API 목록, test_api_catalog |
| EV17 | 인증/인가가 “왜 필요한지”가 서비스 흐름에 반영되어 있다(비로그인 접근 제한 근거가 동작으로 확인) | 충족 | Auth.require_user 및 권한/역할/매장 검사, 401/403 시험 |
| EV18 | AI API 호출이 서버에서 수행되어 클라이언트에 키가 노출되지 않는다 | 충족 | provider.py, test_live_transport, test_live_adapter_contract |
| EV19 | AI 호출 실패/지연을 고려한 정책이 코드/동작으로 확인된다(타임아웃, 예외 처리, 사용자 안내) | 충족 | asyncio.wait_for, 429/502/504, 복구 시험 |
| EV20 | 대화 로그를 왜 저장하는지(추적/운영/개선) 목적이 문서 또는 기능(로그 조회/확인 절차)로 이어진다 | 충족 | service.md, 과거 문맥, 사용자별 대화 조회 |
| EV21 | 로그에 “운영 추적에 필요한 사건(요청/AI/DB)”이 남아, 문제 발생 시 원인 추적이 가능하다 | 충족 | app.py event/request_id 및 과거 실제 운영 원본 로그 |
| EV22 | 협업 산출물(문서의 역할/작업 요약)이 Git 이력(커밋/PR)과 크게 모순되지 않는다 | 부분 충족 → 문서 개선 후보 | 아래 실제 PR/역할 대응, main 경로 문서 별도 변경. 실제 사람별 기여 증빙은 확인 필요 |

## EV12 — 데이터 접근 분리

- 기존 app.py·business.py·admin_overview.py·shops.py·membership.py의 라우트 SQL을 repositories.py의 이름 있는 데이터 접근 함수로 이동. ChatStore, 인증, 서비스 내 업무 규칙은 유지한다. 라우트가 트랜잭션 BEGIN/BEGIN IMMEDIATE의 소유권을 갖기 때문에 승인 검사·읽기·쓰기가 같은 연결에서 실행된다.
- 설계: HTTP 요청/인가/업무 검증 → repository SQL 데이터 접근 → SQLite. DB 스키마·CRUD 결과 및 API가 동일해야 한다.
- 신규 시험: tests/test_evaluation_repository_boundaries.py (라우트 경계 구조, 트랜잭션 롤백, 회원/상점 요청 격리, 정확한 배포 기준 OpenAPI와 보호 파일 비교). 기존 전체 회귀·컨테이너 백업/재시작·부하를 지정 GitHub Actions에서 재실행한다. 실행 증거 전에는 PASS가 아니다.

## EV22 — 실제 협업 및 작업 요약

| 근거 | 작업 내용 및 실제 경로 | 상태 |
|---|---|---|
| [PR #26](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/pull/26) | 최종 통합 후보, 5593b6b 제품 브랜치 병합 | MERGED 확인 |
| [PR #28](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/pull/28) | 가입 승인·4역할 화면, membership.py·members.js | MERGED 확인 |
| [PR #32](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/pull/32) | 로그인 유지·공통 왼쪽 메뉴 | MERGED 확인 |
| [PR #37](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/pull/37) | 승인 대기 자동 갱신 | MERGED 확인 |
| [PR #39](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/pull/39) | KP 변경, 코드 이동·업무 지식·백업 안전장치, 0b4b8f21 | MERGED, 운영 배포 기준 |
| B71-EV22-20261217 | ChatGPT 직접 개발 후보; GitHub Actions 자체 검증·Codex Cloud 독립 검증 분리 | 후보 작업 중 |

실제 작업 주체는 원본 PR 작성/승인/검토 기록과 위 개발 원장에 따른다. A00~A10은 논리 역할이며 사람 11명의 기여가 아니다. 실제 사람 팀 명단·계정 매핑·유의미한 개인별 커밋 10회는 별도 필수 산출물로 증거 제공 전 미검증이다. 문서에서 없는 기여를 임의로 만들지 않는다. main의 제품 안내 문서는 별도 문서 전용 PR로 최신 제품 브랜치/실제 서비스/검증 결과를 연결한다.

## EV02 — 2회 이내 실제 AI 시험(사용자 승인)

후보 고정 SHA의 자체 CI/독립검증 및 별도 제품 병합·배포 승인 완료 뒤 실행. 승인된 기존 시험용 고객 계정(자격증명은 보안 입력만), 기존 회원·AI 사용 승인, 모드 live 및 남은 호출 한도 확인. 1회 질문 "평가용 표식: 푸른하늘. 표식만 답해 주세요." 후 2회 질문 "직전에 제가 말한 평가용 표식은 무엇인가요?". 각각 전송은 1회만. 실제 AI 모드·표시·내 기록의 2건·시간·요청 ID의 AI/DB 성공·HTTP 200을 대조. 실패/권한/한도 부족은 중지, 설정/계정/기존 데이터 변경 금지. 유료 AI 승인 호출 최대 2회로 제한(소액 비용 가능); 모의 응답은 실제 PASS가 아니다. 비밀값·회원 정보·운영 대화 원문 공개 금지.

## 최종 출시 관문

- [ ] 현재 후보에서 기존 회귀·신규 구조 시험·정책·하네스·컨테이너·부하 CI 성공.
- [ ] 정확한 대상의 Codex Cloud 독립 원본 검증 또는 이번 릴리스에 대한 별도 생략 승인(생략은 PASS 아님).
- [ ] 별도 제품 병합 승인 및 시험 후보 트리 일치.
- [ ] 별도 Railway 수동 배포 승인 및 최신 SHA, 기존 볼륨·DB·자동 배포 차단 확인.
- [ ] 운영 시험 EV02 두 응답/저장/로그 및 사용자 조회 확인.
- [ ] main의 문서 PR 및 제품 문서 동기화, 실제 개인 기여 자료는 별도 확인.
- [ ] 22문항 판정 재대조 및 사용자 실전 시연. 공식 평가 결과는 평가자가 결정한다.
