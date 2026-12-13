# B7-1 문항별 평가 답변 — 최신 후보

10초 결론, 30초 원리, 1~3분 근거·시연·한계로 확장한다.

[공식 평가](criteria.md) · [추적표](traceability.md) · [평가 현장 안내](EVALUATION_GUIDE.md). 실제 구현 기준의 답변 준비 자료이며 공식 평가와 독립 검증은 별도다.

> **최신 실제 구현 기준 (2026-12-13 KST):** [후보 9a85f93](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/tree/9a85f930b42c21c1b1f68a7346a4bbdf3338aea5) · [후보 추적표](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/9a85f930b42c21c1b1f68a7346a4bbdf3338aea5/docs/evaluation/traceability.md) · [CI 70/70, 4/4](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/actions/runs/49059260909) · [MCP 평가 근거](../../harness/records/B71-MCP-EVALUATION-20261213.md) · [실제 AI·백업 시험](../../harness/records/B71-ACCESSIBILITY-PRESENTATION-20261213.md) · [배포 준비 및 디자인 승인](../../harness/records/B71-release-readiness.md) · [발표·시연](../presentation/B71-MCP-DEMO-20261213.md).
> main의 추적표는 사전 설계본이며 최신 후보의 29개 로컬·모의 PASS / 18개 NOT_VERIFIED 판정은 위 후보 추적표에서 확인한다. 아래는 실제 코드·시험 및 남은 한계를 설명하는 평가 준비 자료이지 공식 평가 합격, 독립 검토 완료, 팀원별 기여 또는 학습자 직접 구술을 뜻하지 않는다. 공식 문항과 내부 ID·판정은 변경하지 않았다. 현재 공개 서비스는 이전 제품이다.

## B7-1-E01

**공식 질의:** 우리 서비스는 어떤 문제를 해결하는 서비스인가?

**10~30초:** 반복적인 매장 문의와 정보 확인, 예약·주문 접수 관리를 하나의 웹 서비스에서 해결합니다.

**1~3분:** 고객은 상담과 자기 기록을 확인하고, 점주는 자기 매장 정보를 관리하며, 관리자는 회원·매장·사용량을 관리합니다. 외부 결제·배송·예약 시스템 연동은 범위 밖입니다. [explanations](explanations.md#b7-1-e01) · [reproduction](reproduction.md#b7-1-e01)

**근거:** chatbot/app.py, chatbot/business.py; 실제 세 역할 캡처. [증거](evidence.md#b7-1-e01) · **기존 후보 판정:** PASS (로컬).

## B7-1-E02

**공식 질의:** 사용자는 우리 서비스를 통해 어떤 가치를 얻는가?

**10~30초:** 고객은 메뉴·FAQ와 대화를 확인하고, 점주는 동의된 상담 및 내부 신청을 관리할 수 있습니다.

**1~3분:** 업무 흐름을 브라우저 및 API 시험으로 검증했습니다. 사용 시간 절감이나 매출 증가를 실제 고객 대상으로 측정하지는 않았습니다. [explanations](explanations.md#b7-1-e02) · [reproduction](reproduction.md#b7-1-e02)

**근거:** tests/test_business.py, tests/test_business_browser.py. [증거](evidence.md#b7-1-e02) · **기존 후보 판정:** PASS (로컬).

## B7-1-E03

**공식 질의:** 현재 기술 스택을 선택한 합리적인 근거가 있는가?

**10~30초:** 공식 환경인 Python·FastAPI를 사용하고 SQLite와 HTTPX를 결합했습니다.

**1~3분:** FastAPI의 요청 검증과 비동기 HTTP 처리, SQLite의 간편한 단일 서버 운영이 학습 목표와 맞습니다. 실제 후보는 Python 3.12 기반 Docker 이미지 및 고정 의존성을 사용합니다. 사용자의 선택 이유 구술은 별도입니다. [explanations](explanations.md#b7-1-e03) · [reproduction](reproduction.md#b7-1-e03)

**근거:** requirements.txt, Dockerfile, chatbot/app.py. [증거](evidence.md#b7-1-e03) · **기존 후보 판정:** NOT_VERIFIED.

## B7-1-E04

**공식 질의:** 다른 대안과 비교했을 때 현재 기술을 선택한 이유는 무엇인가?

**10~30초:** FastAPI는 요청 검증과 비동기 처리가 편리하고 SQLite는 별도 DB 서버 설치 부담이 적습니다.

**1~3분:** Flask·Django와 서버형 PostgreSQL 등은 대안입니다. 현재는 단일 서비스의 학습·재현 편의를 우선했으며, 대규모 동시 쓰기가 필요하면 서버형 DB를 검토합니다. 다른 스택을 실제 벤치마크한 것은 아닙니다. [explanations](explanations.md#b7-1-e04) · [reproduction](reproduction.md#b7-1-e04)

**근거:** chatbot/store.py, chatbot/provider.py, docs/service.md. [증거](evidence.md#b7-1-e04) · **기존 후보 판정:** NOT_VERIFIED.

## B7-1-E05

**공식 질의:** 현재 코드 및 시스템 구조는 사용자 증가를 감당할 수 있는가?

**10~30초:** 소규모 합성 동시 요청은 통과했지만 운영 최대 수용 인원은 아직 알 수 없습니다.

**1~3분:** 1·4·8명 시험의 성공률은 각각 100%, 최대 개별 응답은 60.0·76.5·152.3ms였습니다. 모의 제공자 대기 50ms, 임시 DB 조건이며 실제 운영 성능 보장은 아닙니다. [explanations](explanations.md#b7-1-e05) · [reproduction](reproduction.md#b7-1-e05)

**근거:** MCP 평가 기록 §2, E05/E06. [증거](evidence.md#b7-1-e05) · **기존 후보 판정:** NOT_VERIFIED.

## B7-1-E06

**공식 질의:** 감당하기 어려워지는 지점은 어디인가?

**10~30초:** 주요 병목 후보는 SQLite 쓰기 경합과 외부 AI 지연·한도입니다.

**1~3분:** SQLite 잠금 주입 시 2068.4ms 후 503을 반환하고 해제 후 정상 저장했습니다. AI 실제 지연 분포, CPU·메모리·네트워크별 운영 병목은 추가 측정 대상입니다. [explanations](explanations.md#b7-1-e06) · [reproduction](reproduction.md#b7-1-e06)

**근거:** MCP 평가 기록 §2, chatbot/store.py. [증거](evidence.md#b7-1-e06) · **기존 후보 판정:** NOT_VERIFIED.

## B7-1-E07

**공식 질의:** 한계에 도달했을 때 어떤 구조로 확장하거나 변경할 수 있는가?

**10~30초:** 필요하면 서버형 DB, 공유 세션 및 동시 요청 제어와 여러 서버로 확장할 수 있습니다.

**1~3분:** 현재 단일 Uvicorn 워커와 SQLite를 사용합니다. 단순히 복제본만 늘리면 DB 파일과 사용자별 진행 상태가 분리될 수 있으므로 공유 저장소·멱등성·로드밸런서·제공자 한도를 함께 설계해야 합니다. 확장은 제안이며 미구현입니다. [explanations](explanations.md#b7-1-e07) · [reproduction](reproduction.md#b7-1-e07)

**근거:** Dockerfile, chatbot/app.py, chatbot/store.py. [증거](evidence.md#b7-1-e07) · **기존 후보 판정:** NOT_VERIFIED.

## B7-1-E08

**공식 질의:** 캐시정책이 적절하게 설정되어 있는가?

**10~30초:** 현재 HTML·CSS·JS와 API 응답에는 no-store 정책을 적용했습니다.

**1~3분:** 서버 미들웨어가 Cache-Control: no-store를 지정합니다. 로컬 화면 자원 9/9에서 실제 헤더를 확인했습니다. 최신 외부 프록시의 정책은 별도 확인이 필요합니다. [explanations](explanations.md#b7-1-e08) · [reproduction](reproduction.md#b7-1-e08)

**근거:** chatbot/app.py; MCP 평가 기록 E08/E09. [증거](evidence.md#b7-1-e08) · **기존 후보 판정:** PASS (로컬).

## B7-1-E09

**공식 질의:** 배포시 사용자가 예전 캐시된 페이지를 보고 있다면 어떻게 무효화 할 수 있을까?

**10~30초:** 현재는 no-store로 새 요청에서 오래된 응답이 재사용되는 위험을 줄입니다.

**1~3분:** 이미 열린 탭은 새로고침해야 합니다. 장기 캐시 도입 시 파일 해시 기반 이름과 HTML 재검증, CDN 무효화를 고려합니다. 최신 제품 외부 배포 전후 캐시 비교는 미실시입니다. [explanations](explanations.md#b7-1-e09) · [reproduction](reproduction.md#b7-1-e09)

**근거:** chatbot/app.py; MCP 평가 기록 E09. [증거](evidence.md#b7-1-e09) · **기존 후보 판정:** NOT_VERIFIED.

## B7-1-E10

**공식 질의:** 외부 서비스(AI API 등)에 장애가 발생하면 우리 서비스는 어떻게 동작하는가?

**10~30초:** AI 장애는 오류 응답으로 처리하여 서비스가 비정상 종료되지 않도록 합니다.

**1~3분:** 429·502·504를 구분하고 요청 ID와 실패 이벤트를 기록합니다. 실패한 대화는 저장하지 않습니다. 모의 장애 및 복구 시험은 통과했으나 실제 제공자 장애를 유발하지 않았습니다. [explanations](explanations.md#b7-1-e10) · [reproduction](reproduction.md#b7-1-e10)

**근거:** chatbot/provider.py, chatbot/app.py; CI 회귀. [증거](evidence.md#b7-1-e10) · **기존 후보 판정:** PASS (로컬).

## B7-1-E11

**공식 질의:** `429 Too Many Requests`가 발생하면 어떻게 처리하는가?

**10~30초:** 429는 요청 제한 초과이며 유효한 Retry-After를 사용자에게 안내합니다.

**1~3분:** 제공자의 숫자 또는 날짜 형식 대기 시간을 초로 변환해 전달합니다. 자동 재시도하지 않습니다. 실제 공급자 한도 초과는 모의 시험과 구분합니다. [explanations](explanations.md#b7-1-e11) · [reproduction](reproduction.md#b7-1-e11)

**근거:** chatbot/provider.py, chatbot/web/chat.js. [증거](evidence.md#b7-1-e11) · **기존 후보 판정:** PASS (로컬).

## B7-1-E12

**공식 질의:** 외부 서비스가 응답하지 않으면 얼마나 기다린 후 요청을 중단하는가?

**10~30초:** AI 기본 대기 한도는 10초이고 설정 가능한 최댓값은 30초입니다.

**1~3분:** HTTPX 제한 시간과 asyncio.wait_for를 함께 적용하고 AI_TIMEOUT 504로 안내합니다. 브라우저 요청은 60초 제한입니다. 현재 Railway의 실제 설정값은 권한상 미확인입니다. [explanations](explanations.md#b7-1-e12) · [reproduction](reproduction.md#b7-1-e12)

**근거:** chatbot/settings.py, chatbot/provider.py, chatbot/web/chat.js. [증거](evidence.md#b7-1-e12) · **기존 후보 판정:** PASS (로컬).

## B7-1-E13

**공식 질의:** Timeout, Retry, Fallback 정책은 어떻게 구성되어 있는가?

**10~30초:** 외부 호출은 제한 시간 내 한 번만 시도하며 실패하면 오류를 안내합니다.

**1~3분:** 자동 재호출은 과금 및 중복 위험 때문에 사용하지 않습니다. mock은 별도 설정된 시험 모드이며 장애 시 실제 응답을 대신 꾸며 내는 자동 전환이 아닙니다. 저장된 성공 결과는 같은 제출 ID로 재사용할 수 있습니다. [explanations](explanations.md#b7-1-e13) · [reproduction](reproduction.md#b7-1-e13)

**근거:** chatbot/provider.py, chatbot/app.py, chatbot/settings.py. [증거](evidence.md#b7-1-e13) · **기존 후보 판정:** PASS (로컬).

## B7-1-E14

**공식 질의:** 다른 외부서비스로 쉽게 교체가 가능한 구조인가?

**10~30초:** 제공자 호출을 별도 어댑터로 분리하여 교체 범위를 줄였습니다.

**1~3분:** HTTPX의 Chat Completions 요청·응답 형식을 사용합니다. 다른 형식의 공급자는 어댑터 변경과 보안·비용 검증이 필요합니다. 승인된 실제 호출 설정은 특정 HTTPS 경로와 모델로 제한됩니다. [explanations](explanations.md#b7-1-e14) · [reproduction](reproduction.md#b7-1-e14)

**근거:** chatbot/provider.py, chatbot/settings.py. [증거](evidence.md#b7-1-e14) · **기존 후보 판정:** PASS (로컬).

## B7-1-E15

**공식 질의:** 서비스 장애가 발생했을 때 로그를 기반으로 원인을 파악하고 복구할 수 있는가?

**10~30초:** 요청 ID와 구조화 이벤트로 요청, AI 호출, 저장의 실패 지점을 추적합니다.

**1~3분:** DB 잠금 시험의 503 및 해제 후 정상 저장, 실제 AI 제한 시험의 의도적 실패, Railway 기존 배포 복구 기록을 근거로 설명할 수 있습니다. 운영 장애 전체의 복구를 보증하지 않습니다. [explanations](explanations.md#b7-1-e15) · [reproduction](reproduction.md#b7-1-e15)

**근거:** chatbot/app.py; MCP 평가 및 실제 AI/백업 기록. [증거](evidence.md#b7-1-e15) · **기존 후보 판정:** PASS (로컬).

## B7-1-E16

**공식 질의:** 로그는 어디에, 어떤 형식으로 저장하는가?

**10~30초:** 서버는 Uvicorn 로그 출력에 JSON 형식 이벤트를 남깁니다.

**1~3분:** UTC 시각, 요청 ID, 이벤트, 상태·경과 시간 등을 연결하며 질문·답변·키·토큰은 이벤트 필드에 넣지 않습니다. Railway 로그의 장기 보존 정책은 미확인입니다. [explanations](explanations.md#b7-1-e16) · [reproduction](reproduction.md#b7-1-e16)

**근거:** chatbot/app.py, docs/service.md. [증거](evidence.md#b7-1-e16) · **기존 후보 판정:** PASS (로컬).

## B7-1-E17

**공식 질의:** 어떤 수준의 로그를 남겨야 하는가?

**10~30초:** 정상 흐름은 INFO, AI 및 DB 실패는 WARNING 등으로 구분합니다.

**1~3분:** request_received, ai_call_start, ai_call_success/failure, db_save_success/failure 등을 활용합니다. 민감한 본문과 키는 남기지 않습니다. 실제 운영 로그의 보존 기간 및 전체 누출 감사는 별도입니다. [explanations](explanations.md#b7-1-e17) · [reproduction](reproduction.md#b7-1-e17)

**근거:** chatbot/app.py. [증거](evidence.md#b7-1-e17) · **기존 후보 판정:** PASS (로컬).

## B7-1-E18

**공식 질의:** DB 또는 백엔드 서버에 장애가 발생하면 서비스는 어떻게 동작하는가?

**10~30초:** DB 저장 실패는 503 DB_UNAVAILABLE로 안내하고 성공으로 표시하지 않습니다.

**1~3분:** 잠금 주입 시험에서 저장되지 않았음을 확인한 뒤 잠금 해제 후 같은 제출 ID로 재시도하여 한 건을 저장했습니다. 프로세스가 중단되면 프록시 및 상태 점검으로 감지해야 합니다. [explanations](explanations.md#b7-1-e18) · [reproduction](reproduction.md#b7-1-e18)

**근거:** chatbot/app.py; MCP 평가 기록 E19/E20. [증거](evidence.md#b7-1-e18) · **기존 후보 판정:** PASS (로컬).

## B7-1-E19

**공식 질의:** DB 또는 서버에 장애가 발생할 수 있는 주요 원인은 무엇인가?

**10~30초:** DB 잠금, 권한·디스크 문제, 프로세스 종료 및 자원 부족 등이 원인 후보입니다.

**1~3분:** 실제로 재현한 장애는 SQLite 쓰기 잠금입니다. Railway 절전 상태에서 SSH 활성 배포가 없었던 문제는 기존 이미지 재배포로 해결했습니다. 디스크 고갈 등은 주입하지 않았습니다. [explanations](explanations.md#b7-1-e19) · [reproduction](reproduction.md#b7-1-e19)

**근거:** MCP 평가 기록 E19; 실제 AI/백업 기록. [증거](evidence.md#b7-1-e19) · **기존 후보 판정:** NOT_VERIFIED.

## B7-1-E20

**공식 질의:** 장애 발생 후 어떻게 감지하고 복구하는가?

**10~30초:** /healthz와 /readyz 및 요청 로그를 확인하고 복구 후 데이터를 검증합니다.

**1~3분:** 기존 SQLite 백업과 별도 복원 7/7, 후보 스키마 전환 9→13개 테이블이 통과했습니다. /readyz는 읽기 상태를 확인하며 실제 AI 호출 또는 DB 쓰기까지 확인하지는 않습니다. 운영 DB 자체의 복원은 미실시입니다. [explanations](explanations.md#b7-1-e20) · [reproduction](reproduction.md#b7-1-e20)

**근거:** chatbot/app.py; 실제 AI/백업 기록; 배포 준비 기록. [증거](evidence.md#b7-1-e20) · **기존 후보 판정:** PASS (로컬).

## B7-1-E21

**공식 질의:** 인증(Authentication)과 인가(Authorization)는 어떻게 처리하는가?

**10~30초:** 인증은 로그인 사용자를 확인하고 인가는 서버에서 역할과 자원 범위를 검사합니다.

**1~3분:** PBKDF2-SHA256과 솔트로 비밀번호를 처리하고 세션 토큰은 해시로 저장합니다. 로그인 토큰과 서버 DB를 대조하고 사용자·점주 매장·관리자 권한을 검사합니다. 교차 접근 거부 회귀를 통과했습니다. [explanations](explanations.md#b7-1-e21) · [reproduction](reproduction.md#b7-1-e21)

**근거:** chatbot/auth.py, chatbot/app.py, chatbot/shops.py, chatbot/business.py. [증거](evidence.md#b7-1-e21) · **기존 후보 판정:** PASS (로컬).

## B7-1-E22

**공식 질의:** 동일한 사용자가 여러 기기에서 동시에 접속하면 어떻게 처리하는가?

**10~30초:** 기기별 독립 세션을 발급하고 로그아웃 시 현재 세션만 폐기합니다.

**1~3분:** 기본 만료는 900초입니다. 브라우저는 토큰을 페이지 메모리에 보관하며 서버에서 만료·폐기를 확인합니다. 실제 여러 기기의 운영 환경 시험은 별도입니다. [explanations](explanations.md#b7-1-e22) · [reproduction](reproduction.md#b7-1-e22)

**근거:** chatbot/auth.py, chatbot/settings.py, chatbot/web/chat.js. [증거](evidence.md#b7-1-e22) · **기존 후보 판정:** PASS (로컬).

## B7-1-E23

**공식 질의:** 악의적인 사용자 입력은 어떻게 검증하고 차단하는가?

**10~30초:** 서버에서 입력의 길이·형식·권한을 검사하고 SQL 매개변수와 안전한 화면 출력을 사용합니다.

**1~3분:** 질문은 1~2000자 및 공백 제거 후 검증합니다. 사용자·매장 범위를 확인하고 외부 정보는 프롬프트에서 데이터로 구분합니다. 실제 LLM 공격 전체를 막는다고 주장하지 않습니다. [explanations](explanations.md#b7-1-e23) · [reproduction](reproduction.md#b7-1-e23)

**근거:** chatbot/app.py, chatbot/store.py, chatbot/provider.py, chatbot/web/chat.js. [증거](evidence.md#b7-1-e23) · **기존 후보 판정:** PASS (로컬).

## B7-1-E24

**공식 질의:** 쿠키가 위변조되면 어떻게 탐지하고 대응하는가?

**10~30초:** 이 서비스는 쿠키 인증이 아니라 Authorization Bearer 토큰을 사용합니다.

**1~3분:** 쿠키에만 유효 토큰을 넣으면 401, 잘못된 Bearer도 401, 정상 Bearer는 200인 로컬 시험을 수행했습니다. 서명 쿠키 위변조 시험으로 해석하면 안 됩니다. [explanations](explanations.md#b7-1-e24) · [reproduction](reproduction.md#b7-1-e24)

**근거:** chatbot/auth.py; MCP 평가 기록 E24. [증거](evidence.md#b7-1-e24) · **기존 후보 판정:** NOT_VERIFIED.

## B7-1-E25

**공식 질의:** 응답 시간이 길어질 경우 사용자에게 진행 상태를 어떻게 안내하는가?

**10~30초:** 답변 대기 상태를 안내하고 처리 중 중복 입력·버튼을 제한합니다.

**1~3분:** 화면에서 답변을 기다리는 중이라고 표시하고 완료나 실패 후 조작 상태를 복원합니다. role=status와 aria-live를 이용합니다. 실제 사용자 체감 지연은 측정하지 않았습니다. [explanations](explanations.md#b7-1-e25) · [reproduction](reproduction.md#b7-1-e25)

**근거:** chatbot/web/chat.js, chatbot/web/chat.html; 브라우저 회귀. [증거](evidence.md#b7-1-e25) · **기존 후보 판정:** PASS (로컬).

## B7-1-E26

**공식 질의:** 오류가 발생했을 때 사용자에게 어떤 정보를 제공하는가?

**10~30초:** 사용자가 조치할 수 있는 오류 안내와 요청 ID를 제공합니다.

**1~3분:** AI 지연, 한도 초과, 인증 실패, DB 장애와 가격 변경 등을 구분해 표시하고 내부 스택이나 키를 제공하지 않습니다. 서버 로그의 요청 ID로 상세 원인을 확인할 수 있습니다. [explanations](explanations.md#b7-1-e26) · [reproduction](reproduction.md#b7-1-e26)

**근거:** chatbot/app.py, chatbot/web/chat.js. [증거](evidence.md#b7-1-e26) · **기존 후보 판정:** PASS (로컬).

## B7-1-E27

**공식 질의:** 클라이언트의 네트워크가 느리거나 연결이 끊어지면 어떻게 처리하는가?

**10~30초:** 연결 지연·단절 시 오류를 안내하고 같은 질문의 제출 ID를 유지합니다.

**1~3분:** 브라우저 요청 제한은 60초입니다. 같은 페이지에서 변경되지 않은 질문의 pending 제출 ID를 재사용합니다. 서버 처리가 이미 끝났을 가능성과 새로고침 후 ID 소실 한계를 구분합니다. [explanations](explanations.md#b7-1-e27) · [reproduction](reproduction.md#b7-1-e27)

**근거:** chatbot/web/chat.js, chatbot/app.py; 브라우저 회귀. [증거](evidence.md#b7-1-e27) · **기존 후보 판정:** PASS (로컬).

## B7-1-E28

**공식 질의:** 요청 실패 후 사용자가 안전하게 다시 시도할 수 있는가?

**10~30초:** 이미 저장된 같은 제출 ID의 답변은 재사용하고 동일 사용자 진행 중 요청은 차단합니다.

**1~3분:** 서버는 사용자·질문·매장 범위를 비교합니다. 내부 주문도 요청 키를 사용합니다. AI 응답 후 DB 저장 전에 실패하면 재전송 시 실제 API 비용이 다시 발생할 수 있습니다. 완전한 분산 멱등성을 보장하지 않습니다. [explanations](explanations.md#b7-1-e28) · [reproduction](reproduction.md#b7-1-e28)

**근거:** chatbot/app.py, chatbot/store.py, chatbot/business.py. [증거](evidence.md#b7-1-e28) · **기존 후보 판정:** PASS (로컬).

## B7-1-E29

**공식 질의:** UI/UX를 고려했는가?

**10~30초:** 고객·점주·관리자의 목적에 맞춰 별도 화면을 만들었습니다.

**1~3분:** 최신 후보의 PC·모바일 6개 캡처와 접근성 시험을 확인했고 사용자가 세 역할 디자인을 승인했습니다. 사용자 만족도 및 전체 사용성 평가는 별도입니다. [explanations](explanations.md#b7-1-e29) · [reproduction](reproduction.md#b7-1-e29)

**근거:** chatbot/web/chat.html; CI 산출물 16653226052; 디자인 승인 기록. [증거](evidence.md#b7-1-e29) · **기존 후보 판정:** PASS (로컬).

## B7-1-E30

**공식 질의:** 서비스 목적에 맞는 UI/UX인가?

**10~30초:** 고객은 질문·내 기록·매장 정보, 점주는 자기 매장 업무, 관리자는 플랫폼 관리에 집중하도록 구성했습니다.

**1~3분:** 실제 API와 화면을 연결했으며 미측정 수치는 임의로 표시하지 않습니다. 예약·주문은 내부 접수이며 외부 결제 완료가 아닙니다. 운영 시연은 아직 남아 있습니다. [explanations](explanations.md#b7-1-e30) · [reproduction](reproduction.md#b7-1-e30)

**근거:** chatbot/web/business.js, chatbot/web/owner.js, chatbot/web/system-admin.js. [증거](evidence.md#b7-1-e30) · **기존 후보 판정:** PASS (로컬).

## B7-1-E31

**공식 질의:** UI와 UX의 차이는?

**10~30초:** UI는 화면과 조작 요소이고 UX는 사용 과정 전체의 경험입니다.

**1~3분:** 우리 서비스에서는 질문 입력창과 버튼이 UI이고, 로그인부터 상담·기록 조회·오류 안내·재시도까지의 경험이 UX입니다. 실제 승인 화면을 예로 설명할 수 있으나 학습자 구술은 별도입니다. [explanations](explanations.md#b7-1-e31) · [reproduction](reproduction.md#b7-1-e31)

**근거:** 실제 세 역할 캡처; 발표 원고. [증거](evidence.md#b7-1-e31) · **기존 후보 판정:** NOT_VERIFIED.

## B7-1-E32

**공식 질의:** `await` 키워드는 무엇을 의미하는가?

**10~30초:** await는 비동기 작업이 완료될 때까지 현재 코루틴을 기다리게 하고 제어권을 양보할 수 있게 합니다.

**1~3분:** provider.py에서 HTTPX 응답을 await합니다. 모든 함수가 자동 비동기가 되는 것은 아니며 CPU 작업이나 동기 I/O가 이벤트 루프를 막을 수 있습니다. 실제 사용자 구술은 별도입니다. [explanations](explanations.md#b7-1-e32) · [reproduction](reproduction.md#b7-1-e32)

**근거:** chatbot/provider.py, chatbot/app.py. [증거](evidence.md#b7-1-e32) · **기존 후보 판정:** NOT_VERIFIED.

## B7-1-E33

**공식 질의:** 비동기 처리는 어떤 원리로 동작하는가?

**10~30초:** I/O 대기 중 이벤트 루프가 다른 실행 가능한 작업을 처리하는 방식입니다.

**1~3분:** AI 요청은 비동기 HTTP로 처리하고 주요 동기 DB 접근은 스레드풀에 맡깁니다. 1·4·8명 합성 시험은 이 구조의 제한적 근거이지 운영 부하 증명은 아닙니다. [explanations](explanations.md#b7-1-e33) · [reproduction](reproduction.md#b7-1-e33)

**근거:** chatbot/app.py, chatbot/provider.py; MCP 평가 기록. [증거](evidence.md#b7-1-e33) · **기존 후보 판정:** NOT_VERIFIED.

## B7-1-E34

**공식 질의:** 이벤트 루프(Event Loop)는 무엇인가?

**10~30초:** 이벤트 루프는 실행할 코루틴과 I/O 완료 이벤트를 관리하는 실행 구조입니다.

**1~3분:** await 중 다른 작업을 실행할 수 있으며 동기 블로킹 호출은 다른 요청까지 지연시킬 수 있습니다. 단일 워커라는 현재 구성과 연결해서 설명합니다. 학습자 설명은 미검증입니다. [explanations](explanations.md#b7-1-e34) · [reproduction](reproduction.md#b7-1-e34)

**근거:** chatbot/app.py, chatbot/provider.py, Dockerfile. [증거](evidence.md#b7-1-e34) · **기존 후보 판정:** NOT_VERIFIED.

## B7-1-E35

**공식 질의:** 웹 표준과 접근성 기준을 준수하고 있는가?

**10~30초:** HTML 레이블, 키보드 초점, 상태 안내 및 반응형 화면을 적용했습니다.

**1~3분:** 고객·점주·관리자 키보드 시험 및 320/375/390/1440px 가로 넘침 검사를 통과했습니다. 전체 WCAG 적합성, 화면 읽기 프로그램 및 모든 업무 경로는 미검증입니다. [explanations](explanations.md#b7-1-e35) · [reproduction](reproduction.md#b7-1-e35)

**근거:** chatbot/web/chat.html, tests/test_release_audit_accessibility.py; CI 49059260909. [증거](evidence.md#b7-1-e35) · **기존 후보 판정:** NOT_VERIFIED.

## B7-1-E36

**공식 질의:** 키보드의 `Tab` 키만으로 모든 주요 기능과 버튼에 접근할 수 있는가?

**10~30초:** 세 역할의 주요 Tab/Enter 이동, 입력 레이블과 초점 표시를 시험했습니다.

**1~3분:** 최신 CI에 역할별 키보드 접근 3개 시험이 포함됩니다. 검증된 경로에 한해 통과했으며 모든 기능을 Tab만으로 이용할 수 있다고 일반화하지 않습니다. [explanations](explanations.md#b7-1-e36) · [reproduction](reproduction.md#b7-1-e36)

**근거:** tests/test_release_audit_accessibility.py; CI 49059260909. [증거](evidence.md#b7-1-e36) · **기존 후보 판정:** PASS (로컬).

## B7-1-E37

**공식 질의:** 오픈그래프, 파비콘이 설정되어 있는가?

**10~30초:** HTML에 Open Graph 제목·설명·유형과 SVG 파비콘을 설정했습니다.

**1~3분:** 공유 미리보기용 og:title, og:description, og:type 및 data URI 탭 아이콘을 확인했습니다. 실제 외부 공유 플랫폼 미리보기는 미검증입니다. [explanations](explanations.md#b7-1-e37) · [reproduction](reproduction.md#b7-1-e37)

**근거:** chatbot/web/chat.html. [증거](evidence.md#b7-1-e37) · **기존 후보 판정:** PASS (로컬).

## B7-1-E38

**공식 질의:** 다국어처리는 어떤식으로 처리했는가?

**10~30초:** 현재 화면은 한국어 중심이고 매장 상담 프롬프트는 사용자 언어로 답하도록 지시합니다.

**1~3분:** HTML lang=ko와 UTF-8을 사용합니다. 모든 화면 문구를 번역하는 다국어 UI는 미구현이며 실제 모델의 다국어 품질도 시험하지 않았습니다. [explanations](explanations.md#b7-1-e38) · [reproduction](reproduction.md#b7-1-e38)

**근거:** chatbot/web/chat.html, chatbot/provider.py. [증거](evidence.md#b7-1-e38) · **기존 후보 판정:** NOT_VERIFIED.

## B7-1-E39

**공식 질의:** 현재 코드 구조를 다른 개발자가 쉽게 이해할 수 있는가?

**10~30초:** 모듈 책임을 구분하고 실행 문서·테스트·교안을 준비했습니다.

**1~3분:** app/auth/store/provider/shops/business/admin_overview 및 역할별 화면으로 분리했습니다. 독립 개발자가 처음 코드를 읽고 평가한 결과는 없습니다. [explanations](explanations.md#b7-1-e39) · [reproduction](reproduction.md#b7-1-e39)

**근거:** chatbot/; README.md; GitHub PR #26. [증거](evidence.md#b7-1-e39) · **기존 후보 판정:** NOT_VERIFIED.

## B7-1-E40

**공식 질의:** 새로운 작업자가 코드베이스를 빠르게 파악하고 수정할 수 있는가?

**10~30초:** README·기술 문서·15장 교안과 실습, 시험 및 PR 기록으로 신규 작업자를 안내합니다.

**1~3분:** 실행 위치, 의존성 및 mock 시작 방법을 설명할 수 있습니다. 실제 신규 작업자 독립 재현과 사람 팀원별 기여 10회 이상은 미검증입니다. [explanations](explanations.md#b7-1-e40) · [reproduction](reproduction.md#b7-1-e40)

**근거:** README.md, docs/service.md, docs/chapters/, docs/labs/. [증거](evidence.md#b7-1-e40) · **기존 후보 판정:** NOT_VERIFIED.

## B7-1-E41

**공식 질의:** 각 모듈의 책임과 의존관계가 명확하게 분리되어 있는가?

**10~30초:** HTTP 처리, 인증, DB 저장, AI 제공자, 매장 업무와 관리자 집계를 나눴습니다.

**1~3분:** app.py가 경로와 이벤트를 맡고 auth.py는 세션, store.py는 저장, provider.py는 외부 통신을 담당합니다. shops/business/admin_overview와 역할별 JS가 책임을 나눕니다. 결합도 정량 평가나 독립 리뷰는 별도입니다. [explanations](explanations.md#b7-1-e41) · [reproduction](reproduction.md#b7-1-e41)

**근거:** chatbot/app.py, chatbot/auth.py, chatbot/store.py, chatbot/provider.py. [증거](evidence.md#b7-1-e41) · **기존 후보 판정:** PASS (로컬).

## B7-1-E42

**공식 질의:** 불필요한 API요청이 있는가?

**10~30초:** 처리 중 중복 요청을 제한하고 저장된 답변은 같은 제출 ID로 재사용합니다.

**1~3분:** 사용자별 동시 처리 제한과 실제 모드의 누적 호출 예약을 사용합니다. 주문 중복 억제도 시험했습니다. 운영 전체 브라우저 네트워크 요청 최적화는 별도 측정 대상입니다. [explanations](explanations.md#b7-1-e42) · [reproduction](reproduction.md#b7-1-e42)

**근거:** chatbot/app.py, chatbot/store.py, chatbot/business.py. [증거](evidence.md#b7-1-e42) · **기존 후보 판정:** PASS (로컬).

## B7-1-E43

**공식 질의:** LLM 답변 품질을 개선하기 위해 어떤 노력을 했는가?

**10~30초:** 최근 대화와 공개 매장 정보를 제한된 문맥으로 제공하고 사실·지시를 구분했습니다.

**1~3분:** 최대 최근 3쌍을 구성하고 매장별 문맥을 분리하며 없는 정보나 외부 업무 완료를 꾸미지 않도록 지시합니다. 실제 2회 문맥 시험에 성공했지만 상담 정확도 전체와 공격 방어는 미검증입니다. [explanations](explanations.md#b7-1-e43) · [reproduction](reproduction.md#b7-1-e43)

**근거:** chatbot/provider.py; 실제 AI 시험 기록. [증거](evidence.md#b7-1-e43) · **기존 후보 판정:** PASS (로컬).

## B7-1-E44

**공식 질의:** 답변품질을 정량적으로 혹은 정성적으로 측정하기 위해 어떤 방법을 사용했는가?

**10~30초:** 실제 AI의 기초 문맥을 합성 표식으로 검사해 2/2회 통과했습니다.

**1~3분:** 두 응답에 예상 표식이 포함되는지, 저장 기록 2건인지, 제3회 외부 요청이 차단되는지 확인했습니다. 입력 111·출력 24토큰, 총 135토큰. 표본이 작아 전체 품질 수치로 일반화할 수 없으며 실제 청구도 미대조입니다. [explanations](explanations.md#b7-1-e44) · [reproduction](reproduction.md#b7-1-e44)

**근거:** scripts/b71_live_probe.py; 실제 AI 시험 기록. [증거](evidence.md#b7-1-e44) · **기존 후보 판정:** NOT_VERIFIED.

## B7-1-E45

**공식 질의:** 도커와 VM의 차이는?

**10~30초:** Docker 컨테이너는 일반적으로 호스트 커널을 공유하고 VM은 별도 게스트 운영체제를 실행합니다.

**1~3분:** 우리 후보는 Python 기본 이미지의 digest를 고정하고 일반 사용자 UID 10001로 실행했습니다. 빌드·인증·모의 대화·볼륨 재시작 저장 시험이 통과했습니다. 모든 VM과의 실제 성능 비교는 하지 않았습니다. [explanations](explanations.md#b7-1-e45) · [reproduction](reproduction.md#b7-1-e45)

**근거:** Dockerfile; CI 49059260909 container 로그. [증거](evidence.md#b7-1-e45) · **기존 후보 판정:** NOT_VERIFIED.

## B7-1-E46

**공식 질의:** 서비스 전체적인 흐름을 그림으로 설명할 수 있는가?

**10~30초:** 브라우저에서 FastAPI가 인증·권한을 검증하고 DB 문맥과 AI 어댑터를 연결합니다.

**1~3분:** AI 응답을 받아 SQLite에 저장한 후 화면으로 반환하고 요청 ID를 로그로 연결합니다. 점주·관리자 기능은 별도 역할·매장 검사 경로를 사용합니다. 운영 외부 HTTPS의 최신 후보는 미배포입니다. [explanations](explanations.md#b7-1-e46) · [reproduction](reproduction.md#b7-1-e46)

**근거:** docs/service.md, chatbot/app.py; 발표 구성도. [증거](evidence.md#b7-1-e46) · **기존 후보 판정:** PASS (로컬).

## B7-1-E47

**공식 질의:** 타임존처리는 어떻게 고려했는가?

**10~30초:** DB·로그 시각은 UTC로 기록하고 관리자 일별 통계는 한국 표준시(KST)로 집계합니다.

**1~3분:** chats.created_at은 UTC ISO 8601 형식이며 관리자 집계는 UTC+9 기준 날짜를 사용합니다. 브라우저는 기기 시간대로 표시합니다. 실제 운영 지역별 시간대 전수 시험은 하지 않았습니다. [explanations](explanations.md#b7-1-e47) · [reproduction](reproduction.md#b7-1-e47)

**근거:** chatbot/store.py, chatbot/admin_overview.py, chatbot/web/chat.js. [증거](evidence.md#b7-1-e47) · **기존 후보 판정:** PASS (로컬).
