# 미션 B7-1 · 소상공인 인공지능 챗봇 평가 보고서

로그인한 사용자의 질문을 인공지능(AI)으로 처리하고, 상담 이력을 데이터베이스(DB)에 저장·조회하는 웹 서비스다. 서비스 제공, 구현 구조, 기술 이해도에 대한 평가 근거를 실제 소스코드·시험·운영 기록과 함께 제시한다.

**평가자 바로가기:** [실제 서비스](https://b7-1-chatbot-staging.up.railway.app/) · [스웨거 API 문서](https://b7-1-chatbot-staging.up.railway.app/docs) · [22문항 근거 보고서](#ocr-평가-체크리스트-22문항) · [최신 소스코드](src/backend/chatbot/) · [Railway DB 파일 위치](#railway-db-path) · [최신 운영 검증](#latest-railway-verification) · [시험 결과](#4-검증-결과-및-근거) · [실전 평가 안내](docs/evaluation/EVALUATION_GUIDE.md) · [학습자용 15장 따라하기](docs/README.md)

**라우터 표준화(APIRouter):** 인증·대화·관리·회원·매장·업무·웹·스웨거 등 10개 기능별 라우터 팩토리가 각각 `APIRouter()`를 생성하고 [app.py](src/backend/chatbot/app.py)의 `app.include_router()`로 결합합니다. 기존 주소·HTTP 메서드·응답 형식과 인증/인가·데이터 격리를 그대로 유지하는 내부 구조 변경입니다. 검증 후보이며 병합 및 Railway 배포는 별도 승인 대상입니다.

**스웨거(Swagger UI) 사용:** `/docs`에서 실제 응용 프로그램 인터페이스(API) 명세를 확인하고, `GET` 조회 API를 `Try it out` → `Execute`로 실습합니다. `/openapi.json`은 기계 판독용 명세입니다. 기존 계정으로 로그인한 같은 브라우저에서 접근하거나 해당 API의 Authorization 헤더에 `Bearer <본인 토큰>`을 입력합니다. 기존 서버 권한·세션·CSRF 검사는 유지되며 변경 요청 및 AI 호출은 문서에서 실행하지 않습니다. CDN 없이 같은 서버의 고정 버전 Swagger UI 파일을 사용합니다.

## 1. 평가 요약

| 평가 영역 | 충족 | 부분 충족 | 상세 보고서 |
|---|---:|---:|---|
| 서비스 기능 및 동작 | 6/7 | 1 | [문항 1.1~1.7](#1-서비스-기능-및-동작-평가-7문항) |
| 소스코드 구조 및 구현 | 8/8 | 0 | [문항 2.1~2.8](#2-소스코드-구조-및-구현-평가-8문항) |
| 설계 원리 및 기술 이해도 | 6/7 | 1 | [문항 3.1~3.7](#3-설계-원리-및-기술-이해도-평가-7문항) |
| **합계** | **20/22 (90.9%)** | **2** | [22문항 원문·근거](#ocr-평가-체크리스트-22문항) |

이는 기존 2026-12-18 사전 검증에서 확보된 근거의 충족 비율이며, 공식 평가 점수나 합격 판정은 아니다. 1.2(EV02)는 최신 배포에서 실제 고객 화면·AI 응답·저장까지 연결한 직접 시연 근거, 3.7(EV22)은 실제 기여와 Git 이력을 연결한 증거가 추가로 필요하다. 이번 사용자 확인으로 현재 팀은 1인 개발팀임을 명시하고, [개인 작업·PR·문서 이력](#naito-6)을 추가했다. 이 변경으로 기존 22문항의 사전 판정을 자동 변경하지 않는다.


**네이토(Naito) AI 평가 지적 사항 보완 (2026-12-18)** — 아래 번호는 사용자가 전달한 네이토 평가 번호이며, 기존 OCR 22문항·47개 내부 추적 ID와 별도다. 문서 보완은 네이토 재평가 합격을 의미하지 않는다.

| 지적 문항 | 부족했던 내용 | 보완 근거 바로가기 |
|---|---|---|
| #1 | 문제 정의·타깃·핵심 시나리오 분산 | [세 요소 통합 개요](#naito-1) |
| #5 | DB 확인 SQL·API 안내 부족 | [읽기 전용 SQL·API와 실제 격리 시험](#naito-5) |
| #6 | 팀 역할·개인 작업 요약 부재 | [1인 개발팀 구성 및 AI 역할](#naito-6) |
| #24 | 병합 기록을 찾기 어려움 | [주요 PR 8건·날짜·브랜치·병합 SHA](#naito-24) |
| #31 | 문서와 Git 이력의 대응 근거 부족 | [문서 버전–PR–커밋 대응표](#naito-31) |

### 프로젝트 개요 및 필수 결과물

| 항목 | 내용 |
|---|---|
| 미션 | B7-1 · AI/SW 기초 Term Project · 필수 |
| 공식 학습 기준 | 120시간(실제 투입 시간 아님) · [15장 교안 및 실습](docs/README.md) |
| 해결할 문제 | 소상공인 문의에 답변하고 대화 문맥을 유지하며, 오류 발생 구간을 추적할 수 있는 외부 접속 가능한 웹 서비스 |
| 핵심 기능 | 회원가입·승인·로그인·역할별 화면, 질문과 응답, 사용자별 대화 저장 및 조회, 자동 대체 응답·오류·운영 로그 |
| 기술 스택 | Python 3.12, FastAPI, HTML·CSS·JavaScript, HTTPX, SQLite, Railway |
| 협업·문서 | 브랜치 및 병합 요청(PR), 팀원별 유의미한 커밋 10회 이상 공식 요구사항, 기술 문서·DB 확인 가이드. 현재 1인 개발팀(사용자 확인); AI 보조와 사람 기여 인정 여부 구분 |
| 공식 기준 | [미션 원문](docs/mission.md) · [평가 원문](docs/evaluation/criteria.md) · [요구사항 추적표](docs/evaluation/traceability.md) |

<a id="naito-1"></a>
### 네이토 평가 #1 — 문제 정의·타깃 사용자·핵심 시나리오

**프로젝트 개요:** 소상공인과 고객 사이의 반복 상담을 웹 기반 챗봇으로 지원하고, 로그인한 사용자별로 상담 이력을 보존하여 이후 확인과 장애 추적이 가능하도록 구현한 프로젝트다.

| 구분 | 평가 근거 |
|---|---|
| 문제 정의 | 영업시간·메뉴·예약 등 반복 문의를 사람이 모두 처리하면 응대 부담이 생긴다. 답변이 누락되거나 상담 이력을 찾기 어려운 문제도 있다. AI 호출 실패 시에는 서비스 중단 대신 오류 안내 또는 설정에 따른 자동 대체 응답이 필요하다. |
| 타깃 사용자(대상) | **고객:** 매장 정보·상담·주문·예약이 필요한 이용자. **점주:** 자기 매장 정보와 상담·주문·예약 관리가 필요한 소상공인. **시스템 관리자·최고관리자:** 회원 승인, 권한, AI 이용 및 운영 상태를 관리하는 운영자. |
| 핵심 시나리오 | 승인된 고객 로그인 → 매장 선택 및 질문 입력 → 서버가 본인 권한·입력을 확인 → 서버 AI 호출 또는 정책에 따른 대체 응답 → 웹 화면에 응답·출처 표시 → 사용자별 대화 저장 → 내 대화 기록 조회. |
| 기대 효과 | 반복 문의 응대 지원, 고객의 상담 편의, 사용자별 기록 추적, 장애 원인 확인. 실제 상담 시간 절감 효과나 사업 성과를 수치로 측정한 것은 아니다. |

```mermaid
flowchart LR
    A["고객: 로그인·질문"] --> B["서버: 인증·입력 검증"]
    B --> C["AI 응답 또는 정책에 따른 대체 응답"]
    C --> D["SQLite: 사용자별 상담 저장"]
    D --> E["웹 화면: 응답·내 대화 조회"]
    F["점주: 자기 매장 관리"] --> B
    G["관리자: 승인·운영 관리"] --> B
```

**구현 근거:** [공식 미션 2.2·4.1~4.4](docs/mission.md), [인증 경로](src/backend/chatbot/auth_routes.py), [상담 경로](src/backend/chatbot/chat_routes.py), [대화 저장](src/backend/chatbot/store.py), [매장 업무](src/backend/chatbot/business.py), [회원·권한](src/backend/chatbot/membership.py). 실제 시연 순서는 2절, 배포와 최신 소스의 구분은 아래 표에서 확인한다.

### 확인 기준: 현재 소스와 운영 배포 구분

| 구분 | 확인된 기준 | 증거 |
|---|---|---|
| 현재 main 소스 | 백엔드 `app.py`를 역할별로 분리한 PR #58 병합 완료 | [고정 main 커밋 `bf5b788`](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/commit/bf5b788025328162f5ae02b5fc82a1fd727fee26) · [소스](src/backend/chatbot/app.py) |
| 실제 스테이징 서비스 | 12월 18일 18:25 KST 수동 배포 `06f98cfe-855f-481d-8985-1304f37bbac2` SUCCESS; 배포 소스 `ff7c9f5...`, 최신 역할별 모듈 적용 | [웹 서비스](https://b7-1-chatbot-staging.up.railway.app/) · [배포 기준 소스](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/commit/ff7c9f5f69ae86e0a41c58a0db662a9f56506a1f) · [운영 검증](#latest-railway-verification) |
| 최신 main 자동 시험 | PR #58 후보의 기능 시험 148/148 및 재실행 부하 요청 602/602 성공 | [GitHub Actions](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/actions/runs/50225403717) |

**주의:** PR #58의 분할 소스는 12월 18일 18:25 KST에 실제 배포됐다. 아래 22문항 상세 보고서와 역사 검증표에는 기존 오전 배포 기준의 코드와 관측 시점을 그대로 보존했다. 최신 배포의 직접 확인 결과는 [4절 최신 운영 검증](#latest-railway-verification)에서 별도 확인한다. 이번 README 갱신은 문서만 수정하며 재배포하지 않는다.

## 2. 실제 서비스 및 시연
[실제 챗봇](https://b7-1-chatbot-staging.up.railway.app/)에서 회원가입/로그인 → 질문·이전 문맥 응답 → 내 로그 조회 순서로 시연한다. 외부 장애를 강제로 주입하지 말고 격리 CI의 오류/타임아웃 결과를 사용한다.

**디자인 시안:** [Codyssey AI 챗봇 UI 프로토타입](docs/design/README.md) · [실행형 HTML](docs/design/prototype.html) · [고객용 확정 디자인 원본](docs/design/customer-screen-approved.webp). 현재 시안은 브라우저 내 예시 응답과 데모 로그인만 제공하며 FastAPI·실제 인증·AI API·SQLite·외부 배포와 연결되지 않았다. 디자인 검토 자료이며 실제 기능 구현 또는 미션 인수 증거로 계산하지 않는다.

**안전한 평가 순서:** 실제 사이트 접속 → 승인된 고객 계정으로 로그인 → 질문 및 응답 출처 확인 → 내 대화 기록과 저장 내용 확인 → 요청 식별자로 서버 로그 대조. 고객 계정이나 실제 AI 시연이 확인되지 않았다면 해당 부분을 미확인으로 설명하고 격리 시험 증거를 제시한다. 운영 DB나 외부 AI 장애를 강제로 유발하지 않는다.

## 3. 시스템 구조 및 구현 핵심

웹 화면은 서비스 서버에 질문을 전달한다. 서버는 인증·인가와 입력을 검증하고 이전 대화 문맥을 반영하여 AI에 요청한다. 외부 AI가 실패하면 적용된 정책에 따라 자동 대체 응답 또는 오류 안내를 반환한다. 대화는 SQLite에 사용자별로 저장하고, 요청 식별자로 운영 사건을 추적한다.

```mermaid
flowchart LR
    A["고객 웹 화면"] --> B["FastAPI: 인증·입력 검사"]
    B --> C["AI 제공자 요청"]
    C --> D{"AI 결과"}
    D -->|정상| E["인공지능 응답"]
    D -->|실패| F["대체 정책 또는 오류 안내"]
    E --> G["SQLite 대화 저장"]
    F --> H["허용된 자동 응답 또는 오류"]
    H -->|저장 대상 응답| G
    G --> I["응답 및 내 기록"]
    B --> J["요청 ID와 운영 로그"]
    C --> J
    G --> J
```

| 구성 요소 | 담당 기능 | 코드 및 자료 |
|---|---|---|
| 화면 | 질문 입력, 인공지능/자동 응답 구분, 대화 조회 | [프런트엔드](src/frontend/) |
| 서버 | 경로 등록, 인증·인가, 요청 형식 검사, 오류 처리 | [백엔드](src/backend/chatbot/) |
| AI 연동 | 서버에서 AI API 호출·응답 및 실패 처리 | [provider.py](src/backend/chatbot/provider.py) |
| 데이터 | 계정·대화 저장, 사용자·매장 범위 분리 | [store.py](src/backend/chatbot/store.py) · [repositories.py](src/backend/chatbot/repositories.py) · [데이터 사전·ERD](docs/knowledge/database.md) |
| 보안·운영 | 비밀값은 환경 변수로 관리, 로그로 요청·AI·DB 사건 추적 | [.env.example](.env.example) · [서비스 기술 문서](docs/service.md) |
| 실행 | Python 및 고정 의존성, 외부 접속 가능한 Railway 배포 | [요구 패키지](requirements.txt) · [빠른 시작](docs/README.md#빠른-시작) |

### 백엔드 역할별 파일 분리 — 평가 2.1·2.2 근거

기존 main의 `app.py`는 542줄(27,885바이트, 줄 끝 포함)이었으며, 역할별 8개 모듈로 분리하여 53줄(2,255바이트)로 줄였다. `create_app`은 앱 생성과 경로 등록만 조정한다. 46개 기존 함수·클래스의 본문·인자·데코레이터를 그대로 이동했고 프런트엔드·DB 스키마·기존 API는 수정하지 않았다.

| 파일 | 역할 |
|---|---|
| [app.py](src/backend/chatbot/app.py) | 앱 생성 및 모듈 연결 |
| [app_lifespan.py](src/backend/chatbot/app_lifespan.py) | 시작·종료, DB 초기화·백업, AI 클라이언트 |
| [http_support.py](src/backend/chatbot/http_support.py) | 요청 식별자, 공통 오류 응답, 로그 |
| [http_middleware.py](src/backend/chatbot/http_middleware.py) | 세션·위조 요청 방어(CSRF)·보안 헤더·예외 처리 |
| [schemas.py](src/backend/chatbot/schemas.py) | 요청 데이터 형식·입력 조건 |
| [web_routes.py](src/backend/chatbot/web_routes.py) | 화면 파일 및 서비스 상태 |
| [auth_routes.py](src/backend/chatbot/auth_routes.py) | 가입·로그인·세션·프로필 |
| [admin_routes.py](src/backend/chatbot/admin_routes.py) | 관리자 승인·AI 사용 한도 |
| [chat_routes.py](src/backend/chatbot/chat_routes.py) | 사용자 기록·AI 호출·예외·저장 |

```mermaid
flowchart TD
    A["app.py: create_app"] --> B["app_lifespan.py"]
    A --> C["http_middleware.py"]
    A --> D["web_routes.py"]
    A --> E["auth_routes.py"]
    A --> F["admin_routes.py"]
    A --> G["chat_routes.py"]
    C --> H["http_support.py"]
    E --> I["schemas.py"]
    F --> I
    G --> I
    G --> J["provider.py / store.py"]
```

[분할 검증 기록](harness/records/B71-APP-SPLIT-MAIN-20261218.md) · [API·코드 보호 시험](tests/test_evaluation_repository_boundaries.py). 아래 22문항 보고서의 근거는 2026-12-18 Railway에서 확인한 기존 오전 배포 소스에 고정된 역사 기록이다. 분할은 최신 수동 배포에 적용되었으며 [4절의 운영 검증](#latest-railway-verification)에서 배포 기록 및 실제 관측을 확인한다.

<a id="naito-5"></a>
### 네이토 평가 #5 — DB 확인용 SQL·조회 API 가이드

**평가 목적:** 질문과 응답이 실제로 저장되는지, 로그인한 사용자가 자기 대화를 정확히 다시 볼 수 있는지 확인한다. 구조화 질의어(SQL)로 저장된 행을 확인하고, 응용 프로그램 인터페이스(API)로 동일한 사용자의 대화 이력을 조회한다.

| 확인 대상 | 실제 구현 및 확인 방법 |
|---|---|
| Railway 운영 SQLite 파일 (절대 경로) | **`/app/data/chatbot.sqlite3`** — 사용자 확인 경로이며 Dockerfile 기본 경로 및 Railway 영구 볼륨 `/app/data`와 일치한다. |
| 로컬 실습 SQLite 파일 | `data/chatbot.sqlite3` (별도 설정이 없을 때). `CHAT_DB_PATH` 환경 변수로 위치를 지정한다. |
| `chats` | `id`(대화 ID), `user_id`(사용자 ID), `created_at`(시간), `question`(질문), `answer`(응답) |
| `users` | 사용자 ID와 대화의 외래키(FK) 연결 |
| `store_chat_context` | 매장별 대화 범위. 매장 미지정 조회는 이 테이블에서 매장 연결이 없는 일반 대화만 반환한다. |
| `GET /api/me/chats` | 로그인 사용자의 ID를 서버에서 확인해 본인 대화만 반환한다. `store_id`를 지정하면 접근 가능한 해당 매장으로 범위를 제한한다. |

<a id="railway-db-path"></a>
#### Railway 데이터베이스 파일 위치 (평가자 확인용)

**전체 경로: `/app/data/chatbot.sqlite3`**

| 구분 | 위치 |
|---|---|
| Railway 프로젝트·환경 | `codyssey-ai-chatbot` / `staging` |
| 서비스 | `b7-1-chatbot` |
| 영구 볼륨 이름 | `b71-chat-data` |
| 볼륨 연결 경로 | `/app/data` |
| SQLite 파일명 | `chatbot.sqlite3` |
| 환경 변수 | `CHAT_DB_PATH=/app/data/chatbot.sqlite3` |

[Railway 서비스 관리 화면](https://railway.com/project/c18789b4-7e45-434a-9c65-904676872877/service/af40c27f-3ac7-4075-8e75-f6418814a3ea?environmentId=6ce2352e-6a13-41dd-a00d-1f065f9d8507) · [Dockerfile 경로 설정](Dockerfile). Railway 서비스에 연결된 기존 영구 볼륨과 Docker 기본 경로를 확인했다. 실제 파일 경로는 사용자가 제공한 값이며, 이번 문서 수정에서는 서버 콘솔에서 파일 자체를 열거나 운영 데이터를 조회하지 않았다.

**Railway 서버 콘솔에서 파일 위치 확인 및 읽기 전용 열기** (승인된 관리자, `sqlite3` 설치 환경):

```bash
ls -l /app/data/chatbot.sqlite3
test -f /app/data/chatbot.sqlite3 && sqlite3 -readonly /app/data/chatbot.sqlite3
```

SQLite 프롬프트에서 `.tables`로 테이블 목록을, `.schema chats`로 대화 테이블 구조를 확인하고 `.quit`으로 종료한다. 파일이 없으면 경로를 확인하고 중단한다. `sqlite3` 명령행 도구만 없는 경우에는 운영 환경에 패키지를 설치하지 말고 아래 Python 읽기 전용 조회 방법을 사용한다.

관련 파일: [스키마·ChatStore.list_for_user()](src/backend/chatbot/store.py), [history()](src/backend/chatbot/chat_routes.py), [로그인 처리](src/backend/chatbot/auth_routes.py), [ERD·데이터 사전](docs/knowledge/database.md), [DB 기본 경로](Dockerfile).

**① 데이터베이스 읽기 전용 조회**

이미 정상 실행한 실습 저장소 루트 또는 승인을 받은 서버 콘솔에서 실행한다. 실제 DB 파일이 있어야 하며 `sqlite3` 명령행 도구가 설치된 경우 사용한다. 운영 DB에는 관리자 승인 없이 접근하지 않고, 읽기 전용으로 연결해 시험 계정만 조회한다. 아래 기본 경로는 환경에 따라 달라질 수 있다.

```bash
DB_PATH="${CHAT_DB_PATH:-data/chatbot.sqlite3}"
# Railway 서버 콘솔에서는 설정된 CHAT_DB_PATH 확인 후 사용 (Docker 기본 /app/data/chatbot.sqlite3)
if test -f "$DB_PATH"; then
  sqlite3 -readonly "$DB_PATH"
else
  echo "DB 경로를 확인하세요."
fi
```

SQLite 프롬프트에서 실행:

```sql
.headers on
.mode column
.tables
.schema chats
PRAGMA query_only=ON;
PRAGMA integrity_check;
-- 전체 대화 저장 건수 (대화 본문 없이 확인)
SELECT COUNT(*) AS total_chats FROM chats;
-- 숫자 1은 예시: 반드시 승인된 실습 계정의 실제 숫자 ID로 변경
.parameter init
.parameter set @uid 1
SELECT COUNT(*) AS my_chats
FROM chats WHERE user_id = @uid;
SELECT id, user_id, created_at,
       length(question) AS question_length,
       length(answer) AS answer_length
FROM chats
WHERE user_id = @uid
ORDER BY created_at, id LIMIT 20;
.quit
```

- `PRAGMA integrity_check`의 예상 정상 결과는 `ok`이다. 위 SQL은 질문·응답의 길이와 저장 시각을 보여 준다. 운영 상담 내용을 불필요하게 출력하지 않는다.
- CLI 없이 Python 표준 SQLite 모듈을 사용할 수 있다. 저장소의 실행 환경에서 다음 명령을 실행하고, 승인된 실습 계정의 숫자 ID를 입력한다.

```bash
read -r -p "승인된 실습 사용자 숫자 ID: " B71_UID
B71_UID="$B71_UID" python3 - <<'PY'
import os, sqlite3
from pathlib import Path
from contextlib import closing

path = Path(os.environ.get("CHAT_DB_PATH") or "data/chatbot.sqlite3").resolve()
if not path.is_file():
    raise SystemExit("DB 파일 위치를 확인하세요.")
uid = int(os.environ["B71_UID"])
with closing(sqlite3.connect(path.as_uri() + "?mode=ro", uri=True)) as db:
    db.execute("PRAGMA query_only=ON")
    print("integrity:", db.execute("PRAGMA integrity_check").fetchone()[0])
    print("id | user_id | created_at | question_length | answer_length")
    for row in db.execute("""
        SELECT id, user_id, created_at, length(question), length(answer)
        FROM chats WHERE user_id=? ORDER BY created_at,id LIMIT 20
    """, (uid,)):
        print(*row, sep=" | ")
PY
```

**② 조회 API 확인**

웹 화면에서 사용 중인 본인의 계정으로 확인한다. 아래 예시는 `http://127.0.0.1:8000`에서 실행 중인 실습 서버 기준이다. 외부 서비스는 승인된 HTTPS 주소와 시험 계정을 사용한다. 비밀번호를 명령에 넣지 않고, 토큰과 대화 본문도 출력하지 않는다.

```bash
read -r -p "실습 계정명: " B71_NAME
B71_NAME="$B71_NAME" python3 - <<'PY'
import getpass, json, os
from urllib.request import Request, urlopen
from urllib.error import HTTPError

base = os.environ.get("BASE_URL", "http://127.0.0.1:8000").rstrip("/")
try:
    urlopen(base + "/api/me/chats")
except HTTPError as e:
    print("비로그인 조회:", e.code)  # 예상 401
name = os.environ["B71_NAME"]
password = getpass.getpass("비밀번호: ")
login = Request(base + "/api/auth/login",
                data=json.dumps({"name": name, "password": password}).encode(),
                headers={"Content-Type": "application/json"}, method="POST")
with urlopen(login) as response:
    token = json.load(response)["access_token"]
req = Request(base + "/api/me/chats",
              headers={"Authorization": "Bearer " + token}, method="GET")
with urlopen(req) as response:
    print("조회 HTTP:", response.status)
    records = json.load(response)
    print("일반 대화 건수:", len(records))
    for row in records[:20]:
        print(row["id"], row["created_at"],
              len(row["question"]), len(row["answer"]))
PY
```

- 정상 조회: HTTP 200, JSON 배열의 각 행에 `id`, `created_at`, `question`, `answer`가 포함된다. `user_id`는 인증으로 결정되므로 응답 본문에 없어도 된다.
- SQL과 일반 대화 API의 같은 범위를 비교하려면 SQL에서 `LEFT JOIN store_chat_context sc ON sc.chat_id = c.id`와 `WHERE c.user_id = @uid AND sc.store_id IS NULL` 조건을 적용한다(`chats c`). 위의 전체 SQL은 매장 대화도 포함할 수 있으므로 전체 건수와 API 건수가 반드시 같은 것은 아니다.
- 로그인 실패 또는 401은 계정 승인·로그인 상태를 확인한다. DB 파일 경로가 없으면 해당 환경의 설정을 확인하고 중단한다. 별도 운영 AI 호출·운영 데이터 변경은 하지 않는다.

**③ 실제 재검증 기록 (2026-12-18, ChatGPT 클라우드 환경)**

기준: main [`3a5747b`](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/commit/3a5747b5f62eeeeea59bd964c102cfac3435d137), 실제 저장·인증·채팅 모듈의 Git 파일 지문 일치 확인. 임시 SQLite 파일, 모의 AI(`mode=mock`), 가상 계정 2개에 각 1건 입력 후 FastAPI 시험 클라이언트(TestClient)와 Python SQLite 읽기 전용 연결을 사용했다. Python 3.12.16, SQLite 3.55.0, FastAPI 0.141.1, HTTPX 0.28.1 기준이다.

| 시험 | 실제 관측 결과 |
|---|---|
| 두 계정의 질문 저장 | HTTP 200 두 건, DB 총 2행 |
| 인증 없이 내 로그 조회 | HTTP 401 |
| 인증 후 내 일반 대화 조회 | HTTP 200, 해당 계정 1행 |
| SQL과 API 대조 | 대화 ID·시간·질문·응답 완전 일치 |
| 다른 계정 대화 격리 | 서로 다른 대화 ID, 본인 기록만 조회 |
| DB 무결성 | `ok` |

**판정 범위:** 격리 시험에서 위 결과를 확인했다. 실제 운영 DB, 외부 AI 호출, 위 명령행 SQLite 도구 및 네트워크를 사용하는 API 예시 자체는 별도 실행하지 않았다. CLI 대신 Python SQLite와 TestClient로 SQL·API 계약을 검증했다. 운영 시연은 승인된 계정과 읽기 전용 환경에서 별도로 수행한다. [기존 기능 자동 시험](tests/test_app.py) 및 [평가 재현 절차](docs/evaluation/reproduction.md)도 참고한다.

## 4. 검증 결과 및 근거

<a id="latest-railway-verification"></a>
### 최신 Railway 수동 배포 및 실제 동작 검증 (2026-12-18 KST)

**배포 결과: SUCCESS.** 사용자가 승인한 최신 main의 고정 커밋으로 18:24:50 수동 배포를 시작했고, 18:25:14 성공을 확인했다. 기존 제품 브랜치와 자동 배포 차단 설정은 그대로 유지한 일회성 배포이다. 최신 배포가 이전 배포의 시험·평가 기록을 소급하여 변경하는 것은 아니다.

| 항목 | 관측된 결과 |
|---|---|
| 배포 소스 | [`ff7c9f5f69ae86e0a41c58a0db662a9f56506a1f`](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/commit/ff7c9f5f69ae86e0a41c58a0db662a9f56506a1f) — PR #58 역할별 모듈 분할 및 PR #60까지 포함 |
| 최신 배포 | `06f98cfe-855f-481d-8985-1304f37bbac2` · SUCCESS · [Railway 배포·운영 로그](https://railway.com/project/c18789b4-7e45-434a-9c65-904676872877/service/af40c27f-3ac7-4075-8e75-f6418814a3ea?environmentId=6ce2352e-6a13-41dd-a00d-1f065f9d8507) |
| 복구 대상 | 이전 배포 `df528d66-932b-490e-b020-35a895789be6` / `a8c29dfa...`; Railway에서 복구 가능 상태 확인 (복구 실행은 하지 않음) |
| 기존 영구 저장소 | `b71-chat-data`, `/app/data`, 500 MB, 동일 볼륨 연결 유지. SQLite 파일의 사용자 확인 절대 경로: [`/app/data/chatbot.sqlite3`](#railway-db-path) |
| 운영 보호 | 서비스 설정·환경 변수 이름 목록·자동 배포 차단 패턴 변경 없음. 환경 변수 비밀값은 조회하거나 공개하지 않음. |
| DB 안전 확인 | 기동 직전 기존 SQLite 백업 검증 결과 `status: reused`, 18개 테이블, 147456 바이트(18:25:11 운영 로그). 신규 Railway 볼륨 백업 요청이 거부되어 사용자 승인으로 기존 백업과 동일 영구 저장소를 유지함. 기존 백업은 최신 데이터 전체를 포함한다고 보장하지 않음. |
| 검증 관문 | PR #58 자동 시험 기록을 재사용. 이번 배포에 한해 사용자 별도 승인으로 Codex Cloud 독립 검증 생략; 독립 PASS로 계산하지 않음. |

#### 최신 배포의 실제 접속·로그인·AI·DB 검증

| 시연 항목 | 관측 근거 (KST) | 판정 |
|---|---|---|
| 서비스 시작 | 18:25:11 `Application startup complete`, 서버 정상 기동; 비루트 UID 10001 확인 | 확인 |
| DB 준비 상태 | 18:25:42 [`GET /readyz`](https://b7-1-chatbot-staging.up.railway.app/readyz) HTTP 200, 브라우저 JSON `{"status":"ready"}` | 확인 (DB 읽기) |
| 웹 접속 | 18:25:46 `GET /` HTTP 200, 실제 고객 로그인 화면 표시 | 확인 |
| 실제 로그인 | 18:28:40·18:29:37 `POST /api/auth/login` HTTP 200, 실제 최고관리자 화면 및 로그인 성공 표시 | 확인 (최고관리자) |
| 사용자 정보 | 18:28:41·18:29:38 `GET /api/me` HTTP 200; 최고관리자 권한 표시 확인 | 확인 |
| 관리자 API 목록 | 18:30:07 `GET /api/admin/api-catalog` HTTP 200, 화면상 36개 API 작업·6개 분류·'실제 AI 설정' 표시 | 확인 (설정 표시 자체는 AI 응답 증거 아님) |
| 기존 고객 계정 로그인 | 지정된 고객 계정의 보안 인증 입력이 완료되지 않아 고객 역할 화면을 확인하지 못함 | 미검증 |
| 실제 인공지능 응답 | 신규 질문 전송 0회; 실제 제공자 호출 0회 | 미검증 |
| 신규 질문·응답 DB 저장 및 재조회 | 신규 시험 대화 0건. 기존 백업 재사용 및 DB 읽기 정상과 구별한다. | 미검증 |

**다음 검증(미실행):** 승인된 고객 계정의 로그인 → 개인정보 없는 시험 질문 1회 → 화면에 '인공지능 응답' 출처 표시 확인 → 사용자 본인 대화 기록 새로고침·재조회 → 동일 요청 ID의 `ai_call_start`, `ai_call_success`, `db_save_success`, HTTP 200 대조. '자동 응답'만 나오면 실제 AI 성공이 아니다. 호출 한도·권한을 변경하지 않고, 계정명·비밀번호·토큰·개인 대화 내용을 공개 저장소에 기록하지 않는다.

```mermaid
flowchart LR
    A["최신 배포 SUCCESS"] --> B["웹·DB 읽기 확인"]
    B --> C["최고관리자 로그인 확인"]
    C -. "고객 인증 필요" .-> D["고객 로그인"]
    D --> E["AI 호출·응답"]
    E --> F["DB 저장·내 기록 조회"]
    classDef verified fill:#e7f4eb,stroke:#278348,color:#173d27
    classDef pending fill:#fff2dd,stroke:#aa7925,color:#5f4819
    class A,B,C verified
    class D,E,F pending
```

**평가 해석:** 최신 배포 기준의 접속·로그인·DB 읽기·관리자 API 목록을 직접 확인했다. EV02(고객 질문→AI 응답→저장)는 아직 부분 충족으로 유지한다. 실제 AI 호출 및 신규 DB 저장까지 성공한 것으로 판정하지 않는다. 과거 22문항 보고서·15장 교안 및 네이토 5개 보완 근거는 그대로 보존한다. [최신 채팅 라우트](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/ff7c9f5f69ae86e0a41c58a0db662a9f56506a1f/src/backend/chatbot/chat_routes.py) · [최신 인증 라우트](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/ff7c9f5f69ae86e0a41c58a0db662a9f56506a1f/src/backend/chatbot/auth_routes.py) · [최신 DB 저장 모듈](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/ff7c9f5f69ae86e0a41c58a0db662a9f56506a1f/src/backend/chatbot/store.py).

### 최신 main 역할별 분할 검증 (PR #58)

| 검증 항목 | 확인 결과 |
|---|---|
| 기존 함수·클래스 보존 | 46/46 동일 |
| API 명세·등록 경로 | 35개 공개 API 경로, 54개 등록 경로, OpenAPI 동일 |
| 전체 기능 회귀 시험 | 148/148 통과 |
| 격리 동시 접속 부하 | 1·10·25·50명 조건 재실행 602/602 요청 성공 |
| 컨테이너 실행·DB 보존 | 통과 |
| 검증 체계·운영 지침 | 39/39, 27/27 통과 |

[PR #58 상세 변경](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/pull/58) · [전체 시험 기록](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/actions/runs/50225403717) · [분할 검증 기록](harness/records/B71-APP-SPLIT-MAIN-20261218.md)

최초 부하 시험에서 채팅 HTTP 503이 3건 발생했으나 같은 후보의 재시험에서 성공했다. 원인은 확정되지 않았다. 사용자가 이번 분할에 한해 별도 Codex Cloud 독립 검증 생략을 승인했으므로 독립 검증 완료로 표시하지 않는다. 자동 시험은 모의 AI 및 임시 데이터베이스 기준이며 실제 운영 환경의 무장애를 보증하지 않는다.

### 공식 평가 자료 및 47개 내부 추적 항목
[공식 평가 원문](docs/evaluation/criteria.md) · [요구사항 및 평가 추적표](docs/evaluation/traceability.md) · [미션 요구사항](docs/mission.md)

기존 확정 평가 원문을 유지했으며 주 질문과 하위 질문을 분리하여 47개 추적 ID로 연결했다. 이는 내부 관리 단위 수이며 공식 배점이 아니다. 문항별 평가 사전 설계 및 학습 장 연결을 반영했다. 배포 당시 코드와 실행 근거는 아래 역사 기록에서, 현재 main의 분할 소스는 상단 코드 링크에서 확인한다. 기존 47개 내부 추적 상태의 전수 재판정 및 학습자의 실제 구술 평가는 별도이다.

[실전 평가 안내](docs/evaluation/EVALUATION_GUIDE.md) · [답변 초안](docs/evaluation/answers.md) · [근거 목록](docs/evaluation/evidence.md) · [재현 계획](docs/evaluation/reproduction.md) · [모의 평가](docs/evaluation/rehearsal.md). 공식 채점 방식 및 점수는 확인되지 않았다.

## 5. 문항별 상세 평가 보고서

> 아래 22개 문항은 사용자 제공 평가 원문으로, 기존 문항 순서·판정·도식·근거 표·소스 링크·실제 웹 및 운영 확인 기록을 그대로 보존했다. 이 보고서 내부 '최신 배포'는 당시 오전 검증 기준이며, 실제 최신 18:25 KST 배포의 직접 확인은 [4절 최신 운영 검증](#latest-railway-verification)과 구별한다.

### OCR 평가 체크리스트 (22문항)

사용자가 제공한 문자 인식(OCR, Optical Character Recognition) 결과를 기준으로 원문과 순서를 유지한다. 기존 평가 원문 및 47개 내부 추적 ID와 별도로 관리한다. 체크 표시는 실제 평가 또는 검증 근거를 확인한 뒤 적용하며, 빈 체크박스는 합격·불합격 판정이 아니다.

#### 문항별 근거 보고서 (평가자 열람용)

**보고서 목적:** 미션 7-1 소상공인 챗봇의 평가 기준 22문항에 대해 실제 구현, 처리 흐름, 확인된 시험·운영 증거를 평가자가 직접 찾고 이해할 수 있도록 정리한다. 각 문항의 번호(1.1~3.7)와 기존 내부 식별자(EV01~EV22)를 함께 표기한다.

| 평가 영역 | 문항 수 | 충족 | 부분 충족 |
|---|---:|---:|---:|
| [1. 서비스 기능 및 동작 평가](#1-서비스-기능-및-동작-평가-7문항) | 7 | 6 | 1 |
| [2. 소스코드 구조 및 구현 평가](#2-소스코드-구조-및-구현-평가-8문항) | 8 | 8 | 0 |
| [3. 설계 원리 및 기술 이해도 평가](#3-설계-원리-및-기술-이해도-평가-7문항) | 7 | 6 | 1 |
| **합계** | **22** | **20** | **2** |

**사전 검증: 20/22 충족(90.9%).** 부분 충족은 1.2(EV02) 최신 실제 AI 전체 흐름 시연과 3.7(EV22) 실제 팀원별 기여 증거이다. 공식 점수나 합격 판정은 아니다.

**읽는 방법:** 문항 원문과 판정 → 서술형 설명 → 처리 흐름도 → 근거 표(구현·검증·한계·시연)를 순서대로 읽는다. 각 도식은 실제 구현의 핵심 구조를 단순화한 설명 그림이며 실행 화면 또는 시험 결과 자체가 아니다.

**근거 기준:** 코드 링크는 확인된 배포 소스 [`a8c29dfa702a566dfc0039d670d653b4fd975807`](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/commit/a8c29dfa702a566dfc0039d670d653b4fd975807)에 고정돼 있다. [회귀시험 148개 결과](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/actions/runs/50163116675/job/154691109881)와 [Railway 배포 대시보드](https://railway.com/project/c18789b4-7e45-434a-9c65-904676872877/service/af40c27f-3ac7-4075-8e75-f6418814a3ea)의 2026-12-18 12:47(KST)까지 확인된 기록을 사용한다. 격리 시험, 이전 운영 기록, 최신 운영 기록, 미배포 개발 후보를 분리해 서술했다. 이번 편집은 문서 가독성 개선으로 신규 제품 시험이나 장애 유발·DB 변경·AI 호출·배포를 포함하지 않는다.

#### 1. 서비스 기능 및 동작 평가 (7문항)

##### 1.1 웹 질문 입력과 응답 출력 (EV01)

- [ ] 웹 UI에서 질문 입력이 가능하고, 응답이 화면에 출력된다.

**사전 판정: 충족**

**서술형 설명**

웹 사용자 인터페이스(User Interface, UI)는 고객이 질문을 입력하고 답변을 읽는 화면이다. 질문을 보내면 서버의 상담 결과를 받아 화면에 출력하며, 인공지능 응답과 자동 응답도 구분해 표시한다.

**처리 흐름도**

```mermaid
flowchart LR
    A["고객: 질문 입력"] --> B["전송 버튼"]
    B --> C["POST /api/chat"]
    C --> D["showChat: 응답 표시"]
```

**구현 및 평가 근거**

| 구분 | 확인 내용 |
|---|---|
| 구현 근거 | `chat.html`: 입력창·전송 버튼. `chat.js`: 전송 이벤트와 `showChat`으로 응답 표시. |
| 검증 결과 | 격리 브라우저 시험에서 질문 전송·응답 출처 표시·새로고침 후 기록 유지 확인. 12월 13일 이전 모의 AI 배포의 웹 화면도 확인. |
| 확인 범위·한계 | 12월 18일 최신 고객 화면에서 직접 새 질문을 전송한 증거는 1.2에서 별도로 판단한다. |
| 평가 시 설명·시연 | 고객 화면의 질문 입력창, 전송 버튼, 답변 표시 영역을 순서대로 보여 준다. |
| 코드·문서 근거 | [chat.html:100–104](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/a8c29dfa702a566dfc0039d670d653b4fd975807/src/frontend/chat.html#L100-L104) · [chat.js:438–476](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/a8c29dfa702a566dfc0039d670d653b4fd975807/src/frontend/chat.js#L438-L476) · [chat.js:182–207](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/a8c29dfa702a566dfc0039d670d653b4fd975807/src/frontend/chat.js#L182-L207) |
| 시험 자료 | [test_ai_fallback_browser.py:56–85](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/a8c29dfa702a566dfc0039d670d653b4fd975807/tests/test_ai_fallback_browser.py#L56-L85) |

---

##### 1.2 질문부터 AI 응답까지 전체 흐름 (EV02)

- [ ] 질문 입력 → 서버 처리 → AI API 호출 → 응답 출력 흐름이 끊김 없이 동작한다.

**사전 판정: 부분 충족**

**서술형 설명**

화면에서 받은 질문을 서버가 인증·검증한 뒤 외부 인공지능 응용 프로그램 인터페이스(AI API)에 전달한다. 응답을 데이터베이스(DB)에 저장한 후 화면으로 돌려보낸다. 서버의 성공 로그와 고객 화면의 실제 출력이 함께 있어야 전체 흐름의 증명이 된다.

**처리 흐름도**

```mermaid
flowchart LR
    A["고객 질문"] --> B["서버: 인증·검증"]
    B --> C["AI 제공자"]
    C --> D["DB 저장"]
    D --> E["고객 화면 출력"]
```

**구현 및 평가 근거**

| 구분 | 확인 내용 |
|---|---|
| 구현 근거 | `POST /api/chat` → `AsyncProvider` → 대화 저장 → `showChat`. 요청 식별자(Request ID)로 처리 단계를 연결한다. |
| 검증 결과 | 격리 HTTPS 시험 통과. 12월 17일 이전 배포에서 실제 AI 성공·DB 저장 확인. 12월 18일 10:38:19, 12:47:07, 12:47:15, 12:47:27(KST) 채팅 HTTP 200 네 건과 동일 요청 ID의 AI 시작·성공·DB 저장 성공 확인. |
| 확인 범위·한계 | 최신 운영 로그에는 실제/모의 AI 구분값과 고객 화면 출력 증거가 없다. 따라서 부분 충족이며 자동 응답은 실제 AI 성공으로 계산하지 않는다. |
| 평가 시 설명·시연 | 승인된 고객 계정으로 한 번 질문하고 ‘인공지능 응답’ 표시, 내 대화 기록, 동일 요청의 AI 및 DB 성공 로그를 함께 확인한다. |
| 코드·문서 근거 | [chat.js:438–476](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/a8c29dfa702a566dfc0039d670d653b4fd975807/src/frontend/chat.js#L438-L476) · [app.py:443–535](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/a8c29dfa702a566dfc0039d670d653b4fd975807/src/backend/chatbot/app.py#L443-L535) · [provider.py:57–92](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/a8c29dfa702a566dfc0039d670d653b4fd975807/src/backend/chatbot/provider.py#L57-L92) |
| 시험 자료 | [test_live_transport.py:88–136](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/a8c29dfa702a566dfc0039d670d653b4fd975807/tests/test_live_transport.py#L88-L136) |

---

##### 1.3 질문과 답변의 데이터베이스 저장 (EV03)

- [ ] 사용자 질문/AI 응답이 DB에 저장된다(최소: 사용자/시간/질문/응답 추적 가능).

**사전 판정: 충족**

**서술형 설명**

대화 내용은 화면에만 남겨 두면 나중에 조회하기 어렵다. 파일 기반 데이터베이스(SQLite)에 사용자, 작성 시각, 질문, 답변을 함께 저장하여 다시 조회할 수 있도록 설계했다.

**처리 흐름도**

```mermaid
flowchart LR
    A["사용자 질문 + 답변"] --> B["save_chat"]
    B --> C["SQLite: chats"]
    C --> D["사용자·시각·질문·답변"]
```

**구현 및 평가 근거**

| 구분 | 확인 내용 |
|---|---|
| 구현 근거 | `chats`: `id`, `user_id`, `created_at`(UTC), `question`, `answer`. `save_chat`은 관련 데이터를 하나의 작업 단위(Transaction)로 저장하고 성공 후 응답한다. |
| 검증 결과 | 격리 시험에서 사용자별 저장·분리·재시작 후 기록 유지·시간 값 확인. 최신 배포의 4건은 `db_save_success` 기록이 남았다. |
| 확인 범위·한계 | 이번 문서 변경 중 실제 운영 DB에 SQL을 실행하거나 새 행을 생성하지 않았다. |
| 평가 시 설명·시연 | 내 대화 기록의 질문·답변·시간과 `chats` 테이블 정의를 함께 보여 준다. |
| 코드·문서 근거 | [store.py:25–31](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/a8c29dfa702a566dfc0039d670d653b4fd975807/src/backend/chatbot/store.py#L25-L31) · [store.py:162–177](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/a8c29dfa702a566dfc0039d670d653b4fd975807/src/backend/chatbot/store.py#L162-L177) · [app.py:513–533](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/a8c29dfa702a566dfc0039d670d653b4fd975807/src/backend/chatbot/app.py#L513-L533) |
| 시험 자료 | [test_app.py:124–144](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/a8c29dfa702a566dfc0039d670d653b4fd975807/tests/test_app.py#L124-L144) |

---

##### 1.4 사용자별 대화 기록 조회 (EV04)

- [ ] 사용자 기준으로 대화 로그 조회/추적이 가능하다(내 로그 화면/조회 API/관리자 조회/제공 스크립트 중 1개 이상).

**사전 판정: 충족**

**서술형 설명**

로그인한 사용자가 이전 상담을 다시 확인하는 기능이다. 서버가 인증된 사용자 번호와 매장 범위를 기준으로 조회하기 때문에 다른 사람의 기록이 섞이지 않도록 한다.

**처리 흐름도**

```mermaid
flowchart LR
    A["내 대화 기록 요청"] --> B["세션: 사용자 확인"]
    B --> C["ChatStore: 사용자·매장 범위"]
    C --> D["허용된 대화만 반환"]
```

**구현 및 평가 근거**

| 구분 | 확인 내용 |
|---|---|
| 구현 근거 | `GET /api/me/chats`와 `ChatStore.list_for_user`를 사용하며 내 기록 화면에 결과를 표시한다. |
| 검증 결과 | 격리 시험에서 두 사용자 기록의 분리와 재시작 후 조회를 확인. 12월 18일 12:47:23(KST) 내 기록 조회 HTTP 200 관측. |
| 확인 범위·한계 | 운영 요청의 응답 본문이나 개인정보는 열람·공개하지 않았다. |
| 평가 시 설명·시연 | 내 기록 화면을 열고 타인 데이터 분리 원리는 합성 계정 시험을 근거로 설명한다. |
| 코드·문서 근거 | [app.py:398–406](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/a8c29dfa702a566dfc0039d670d653b4fd975807/src/backend/chatbot/app.py#L398-L406) · [store.py:120–147](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/a8c29dfa702a566dfc0039d670d653b4fd975807/src/backend/chatbot/store.py#L120-L147) · [chat.js:279–285](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/a8c29dfa702a566dfc0039d670d653b4fd975807/src/frontend/chat.js#L279-L285) |
| 시험 자료 | [test_app.py:124–144](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/a8c29dfa702a566dfc0039d670d653b4fd975807/tests/test_app.py#L124-L144) |

---

##### 1.5 AI API 실패·시간 초과 대응 (EV05)

- [ ] AI API 실패/타임아웃 상황에서 서비스가 비정상 종료되지 않는다.

**사전 판정: 충족**

**서술형 설명**

외부 AI가 지연되거나 실패해도 서버 전체가 멈추면 안 된다. 정해진 시간 안에 응답이 없으면 예외를 처리하고, 정책에 따라 자동 안내 또는 정상적인 오류 응답을 반환한다.

**처리 흐름도**

```mermaid
flowchart LR
    A["AI 호출"] --> B{"정상 응답?"}
    B -->|예| C["AI 응답"]
    B -->|아니오| D{"대체 응답 허용?"}
    D -->|예| E["자동 응답"]
    D -->|아니오| F["오류 안내"]
```

**구현 및 평가 근거**

| 구분 | 확인 내용 |
|---|---|
| 구현 근거 | `provider.py`: 시간 제한(Timeout), 오류를 `ProviderError`로 변환. `app.py`: 허용된 공개 매장 정보 기반 자동 응답 또는 오류 응답. 인증·입력·DB 오류는 대체 답변으로 숨기지 않는다. |
| 검증 결과 | 격리 시험: 시간 초과·한도 초과·잘못된 응답·제공자 장애·후속 정상 요청 복구 확인. 12월 17일 이전 배포 HTTP 502 및 `ai_call_failure` 확인. |
| 확인 범위·한계 | 최신 운영 서비스에 인위적 장애를 넣어 시험한 결과는 아니다. |
| 평가 시 설명·시연 | 기존 실패 시험 및 응답 출처 표시를 제시하고 서버가 요청 단위로 예외를 처리한다고 설명한다. |
| 코드·문서 근거 | [provider.py:57–92](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/a8c29dfa702a566dfc0039d670d653b4fd975807/src/backend/chatbot/provider.py#L57-L92) · [app.py:475–533](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/a8c29dfa702a566dfc0039d670d653b4fd975807/src/backend/chatbot/app.py#L475-L533) |
| 시험 자료 | [test_app.py:146–163](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/a8c29dfa702a566dfc0039d670d653b4fd975807/tests/test_app.py#L146-L163) · [test_ai_fallback.py:63–143](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/a8c29dfa702a566dfc0039d670d653b4fd975807/tests/test_ai_fallback.py#L63-L143) |

---

##### 1.6 오류 안내 메시지와 상태 코드 (EV06)

- [ ] 오류 발생 시 사용자에게 오류 안내(메시지/상태코드 등)가 제공된다.

**사전 판정: 충족**

**서술형 설명**

오류가 발생하면 이용자는 해결할 방법을 알아야 하고, 운영자는 문제가 생긴 요청을 찾아야 한다. 서버는 오류 코드와 요청 ID를 반환하며 브라우저는 이해하기 쉬운 메시지로 표시한다.

**처리 흐름도**

```mermaid
flowchart LR
    A["오류 발생"] --> B["서버: 오류 분류"]
    B --> C["HTTP 상태 + 오류 코드"]
    C --> D["사용자 안내"]
    B --> E["요청 ID: 로그 추적"]
```

**구현 및 평가 근거**

| 구분 | 확인 내용 |
|---|---|
| 구현 근거 | `detail`, `request_id` 공통 구조. 대표 상태: 401 미인증, 403 권한 부족, 422 입력 오류, 502 제공자 장애, 503 DB 장애, 504 시간 초과. |
| 검증 결과 | 격리 브라우저 시험에서 시간 초과 안내·자동 응답 라벨 확인. 실제 12월 18일 로그인 전 세션 요청 401, 12월 17일 이전 채팅 502 관측. |
| 확인 범위·한계 | [PR #55](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/pull/55)의 임시 SQLite 잠금·제약·세션 오류 재현 4건 및 관련 회귀 40건은 후보 자체 시험 결과이며 당시 미병합·미배포였다. |
| 평가 시 설명·시연 | 빈 입력 또는 미로그인 보호 API 사례로 상태 코드와 화면 안내를 연결해 설명한다. 운영 DB에 장애를 만들지 않는다. |
| 코드·문서 근거 | [app.py:124–190](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/a8c29dfa702a566dfc0039d670d653b4fd975807/src/backend/chatbot/app.py#L124-L190) · [app.py:475–533](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/a8c29dfa702a566dfc0039d670d653b4fd975807/src/backend/chatbot/app.py#L475-L533) · [chat.js:108–153](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/a8c29dfa702a566dfc0039d670d653b4fd975807/src/frontend/chat.js#L108-L153) |
| 시험 자료 | [test_browser.py:110–149](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/a8c29dfa702a566dfc0039d670d653b4fd975807/tests/test_browser.py#L110-L149) · [test_ai_fallback_browser.py:56–85](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/a8c29dfa702a566dfc0039d670d653b4fd975807/tests/test_ai_fallback_browser.py#L56-L85) |

---

##### 1.7 사용자 입력 검증 (EV07)

- [ ] 사용자 입력 검증(빈 입력/길이 제한 등) 로직이 최소 1개 이상 존재한다.

**사전 판정: 충족**

**서술형 설명**

빈 질문이나 너무 긴 질문이 AI에 전달되지 않도록 화면과 서버에서 검사한다. 화면 검사는 편의를 위한 첫 단계이며 서버에서는 직접 API를 호출하는 요청도 검증한다.

**처리 흐름도**

```mermaid
flowchart LR
    A["질문 입력"] --> B["브라우저 검사"]
    B --> C{"서버 검사: 1~2000자"}
    C -->|유효| D["AI 처리"]
    C -->|오류| E["422: 입력 오류"]
```

**구현 및 평가 근거**

| 구분 | 확인 내용 |
|---|---|
| 구현 근거 | `chat.html`의 필수 입력·최대 길이, Pydantic `Question` 모델의 1~2,000자 제한·추가 필드 거부, 공백 제거 후 `INVALID_INPUT` 검사. |
| 검증 결과 | 격리 시험: 빈 문자열·공백·2,001자·미허용 필드 거부, AI 제공자 호출 없음. |
| 확인 범위·한계 | 문서 작업 중 비정상 요청을 운영 서비스에 추가 전송하지 않았다. |
| 평가 시 설명·시연 | 정상 입력과 잘못된 입력의 시험 결과를 비교하고 서버 검사가 필요한 이유를 설명한다. |
| 코드·문서 근거 | [app.py:59–64](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/a8c29dfa702a566dfc0039d670d653b4fd975807/src/backend/chatbot/app.py#L59-L64) · [app.py:443–475](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/a8c29dfa702a566dfc0039d670d653b4fd975807/src/backend/chatbot/app.py#L443-L475) · [chat.html:100–104](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/a8c29dfa702a566dfc0039d670d653b4fd975807/src/frontend/chat.html#L100-L104) |
| 시험 자료 | [test_app.py:89–109](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/a8c29dfa702a566dfc0039d670d653b4fd975807/tests/test_app.py#L89-L109) |

---

#### 2. 소스코드 구조 및 구현 평가 (8문항)

##### 2.1 FastAPI 프로젝트의 역할 분리 (EV08)

- [ ] FastAPI 프로젝트 구조가 역할 단위로 구분되어 있다(예: router/api, service, model/schema 등).

**사전 판정: 충족**

**서술형 설명**

한 파일에 모든 기능을 넣으면 수정이나 시험이 어렵다. 웹 서버 프레임워크(FastAPI)를 중심으로 인증, AI 통신, 데이터 접근의 책임을 분리하여 유지보수하기 쉽게 구성했다.

**처리 흐름도**

```mermaid
flowchart LR
    A["app.py: 요청 처리"] --> B["auth.py: 인증"]
    A --> C["provider.py: AI 통신"]
    A --> D["store.py / repositories.py: DB"]
```

**구현 및 평가 근거**

| 구분 | 확인 내용 |
|---|---|
| 구현 근거 | `app.py`: 앱 생성·경로 등록. `auth.py`: 인증·세션. `provider.py`: AI 호출. `store.py`, `repositories.py`: 저장·조회. 매장·회원·업무·관리 기능은 관련 모듈 등록. |
| 검증 결과 | 고정 배포 소스에서 각 파일의 책임을 확인했고 동일 트리 회귀 148개 시험 통과. |
| 확인 범위·한계 | 주요 인증·채팅 라우트는 `app.py`에 함께 존재한다. [PR #51](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/pull/51) 모듈 분리 후보를 배포 완료로 계산하지 않는다. |
| 평가 시 설명·시연 | 소스 트리를 열고 각 파일의 책임을 한 문장으로 설명한다. |
| 코드·문서 근거 | [app.py:91–120](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/a8c29dfa702a566dfc0039d670d653b4fd975807/src/backend/chatbot/app.py#L91-L120) · [app.py:537–541](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/a8c29dfa702a566dfc0039d670d653b4fd975807/src/backend/chatbot/app.py#L537-L541) · [auth.py:12–81](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/a8c29dfa702a566dfc0039d670d653b4fd975807/src/backend/chatbot/auth.py#L12-L81) · [provider.py:57–92](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/a8c29dfa702a566dfc0039d670d653b4fd975807/src/backend/chatbot/provider.py#L57-L92) · [store.py:120–147](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/a8c29dfa702a566dfc0039d670d653b4fd975807/src/backend/chatbot/store.py#L120-L147) · [repositories.py:8–51](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/a8c29dfa702a566dfc0039d670d653b4fd975807/src/backend/chatbot/repositories.py#L8-L51) |

---

##### 2.2 기능별 API 라우트 분리 (EV09)

- [ ] API 라우트가 목적에 맞게 분리되어 있다(예: auth, chat, logs 등).

**사전 판정: 충족**

**서술형 설명**

라우트(Route)는 서버의 주소와 처리 기능을 연결하는 규칙이다. 로그인, 새 대화 처리, 대화 기록 조회의 주소를 분리하여 요청 목적을 쉽게 알 수 있도록 한다.

**처리 흐름도**

```mermaid
flowchart LR
    A["사용자 요청"] --> B["/api/auth/... : 인증"]
    A --> C["POST /api/chat : 상담"]
    A --> D["GET /api/me/chats : 기록"]
    A --> E["관리자·매장·회원 기능"]
```

**구현 및 평가 근거**

| 구분 | 확인 내용 |
|---|---|
| 구현 근거 | 인증·채팅·기록 조회 및 관리자·업무 기능별 주소와 처리 함수가 등록된다. |
| 검증 결과 | 격리 API 목록 시험에서 실제 등록 경로·계약 일치 확인. 실제 12월 18일 09:52:42(KST) 관리자 API 목록 200: 36개 작업, 32개 주소, 6개 범주. |
| 확인 범위·한계 | 수치는 해당 관리자 목록 관측 범위이며 모든 내부 경로 수가 아니다. 같은 파일에 정의된 경로도 존재한다. |
| 평가 시 설명·시연 | 관리자 API 목록에서 인증·채팅·조회 주소와 메서드를 비교한다. |
| 코드·문서 근거 | [app.py:262–336](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/a8c29dfa702a566dfc0039d670d653b4fd975807/src/backend/chatbot/app.py#L262-L336) · [app.py:398–406](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/a8c29dfa702a566dfc0039d670d653b4fd975807/src/backend/chatbot/app.py#L398-L406) · [app.py:443–535](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/a8c29dfa702a566dfc0039d670d653b4fd975807/src/backend/chatbot/app.py#L443-L535) · [app.py:537–541](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/a8c29dfa702a566dfc0039d670d653b4fd975807/src/backend/chatbot/app.py#L537-L541) |
| 시험 자료 | [test_api_catalog.py:23–58](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/a8c29dfa702a566dfc0039d670d653b4fd975807/tests/test_api_catalog.py#L23-L58) |

---

##### 2.3 요청·응답 데이터 형식의 일관성 (EV10)

- [ ] 요청/응답 스키마를 사용하거나, 입력/출력 형식을 일관되게 관리한다.

**사전 판정: 충족**

**서술형 설명**

데이터 형식(스키마, Schema)을 정하면 화면과 서버가 어떤 값을 주고받는지 미리 알 수 있다. 입력 오류를 일관되게 막고 성공과 실패 응답을 같은 규칙으로 처리할 수 있다.

**처리 흐름도**

```mermaid
flowchart LR
    A["질문 JSON"] --> B["Question 요청 모델"]
    B --> C{"입력 형식 유효?"}
    C -->|예| D["answer · chat_id · request_id"]
    C -->|아니오| E["detail · request_id"]
```

**구현 및 평가 근거**

| 구분 | 확인 내용 |
|---|---|
| 구현 근거 | `Question`은 질문과 선택적 제출·매장 ID의 형식과 제한을 선언한다. 정상 응답: `answer`, `chat_id`, `chat`, `request_id`. 오류: `detail`, `request_id`. JSON은 구조화된 데이터 교환 형식이다. |
| 검증 결과 | 격리 입력 검증 시험에서 비정상 요청 거부 및 정상 처리, API 목록 시험에서 계약 확인. |
| 확인 범위·한계 | 모든 응답이 별도의 Pydantic 응답 모델로 선언된 것은 아니다. 요청 모델과 일관된 응답 구조가 근거다. |
| 평가 시 설명·시연 | 가상의 질문 요청과 성공·오류 응답 필드 이름을 비교한다. |
| 코드·문서 근거 | [app.py:59–64](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/a8c29dfa702a566dfc0039d670d653b4fd975807/src/backend/chatbot/app.py#L59-L64) · [app.py:73–88](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/a8c29dfa702a566dfc0039d670d653b4fd975807/src/backend/chatbot/app.py#L73-L88) · [app.py:513–533](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/a8c29dfa702a566dfc0039d670d653b4fd975807/src/backend/chatbot/app.py#L513-L533) |
| 시험 자료 | [test_app.py:89–109](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/a8c29dfa702a566dfc0039d670d653b4fd975807/tests/test_app.py#L89-L109) · [test_api_catalog.py:23–58](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/a8c29dfa702a566dfc0039d670d653b4fd975807/tests/test_api_catalog.py#L23-L58) |

---

##### 2.4 인증 처리의 분리와 재사용 (EV11)

- [ ] 인증 처리 로직이 코드 상에서 분리/재사용 가능하게 구성되어 있다(예: dependency, middleware 등).

**사전 판정: 충족**

**서술형 설명**

인증(Authentication)은 사용자가 누구인지 확인하는 절차이다. 공통 인증 로직을 여러 보호 기능에서 재사용하면 중복 코드를 줄이고 같은 보안 기준을 적용할 수 있다.

**처리 흐름도**

```mermaid
flowchart LR
    A["로그인 · 채팅 · 기록 요청"] --> B["공통 인증: Auth"]
    B --> C{"세션 유효?"}
    C -->|예| D["사용자 확인 후 기능 실행"]
    C -->|아니오| E["401: 접근 거부"]
```

**구현 및 평가 근거**

| 구분 | 확인 내용 |
|---|---|
| 구현 근거 | `auth.py`의 `Auth`(비밀번호·세션), `browser_sessions.py`(쿠키 세션), `app.py`의 공통 요청 처리(Middleware)와 보호 API의 사용자 확인 함수. |
| 검증 결과 | 격리 시험에서 미인증 거부·세션 만료·폐기 확인. 실제 12월 18일 로그인 전 세션 요청 401, 로그인 요청 200. |
| 확인 범위·한계 | 인증 코드를 재사용한다는 근거이며 모든 이용자 유형의 최신 시연을 완료한 것은 아니다. |
| 평가 시 설명·시연 | 로그인 처리와 보호 API에서 같은 사용자 확인 기능을 호출하는 코드를 보여 준다. |
| 코드·문서 근거 | [auth.py:12–81](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/a8c29dfa702a566dfc0039d670d653b4fd975807/src/backend/chatbot/auth.py#L12-L81) · [browser_sessions.py:10–58](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/a8c29dfa702a566dfc0039d670d653b4fd975807/src/backend/chatbot/browser_sessions.py#L10-L58) · [app.py:124–190](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/a8c29dfa702a566dfc0039d670d653b4fd975807/src/backend/chatbot/app.py#L124-L190) |
| 시험 자료 | [test_app.py:89–109](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/a8c29dfa702a566dfc0039d670d653b4fd975807/tests/test_app.py#L89-L109) |

---

##### 2.5 데이터베이스 접근 로직의 분리 (EV12)

- [ ] DB 접근 로직이 라우터에 과도하게 섞이지 않고 분리되어 있다(모델/CRUD/리포지토리 등 형태 자유).

**사전 판정: 충족**

**서술형 설명**

라우터는 요청 처리 순서를 결정하고, 저장소 계층(Repository)은 데이터를 조회하고 저장한다. 책임을 나누면 저장 방식이 바뀌거나 시험을 해야 할 때 수정 범위를 줄일 수 있다.

**처리 흐름도**

```mermaid
flowchart LR
    A["채팅 라우터: 업무 흐름"] --> B["save_chat / ChatStore"]
    B --> C["저장소 접근 함수"]
    C --> D["SQLite: 읽기·쓰기"]
```

**구현 및 평가 근거**

| 구분 | 확인 내용 |
|---|---|
| 구현 근거 | `repositories.py`의 공통 조회·수정 함수, `store.py`의 `ChatStore` 저장·조회. 일부 트랜잭션 시작·연결 제어는 업무 계층에 남는다. |
| 검증 결과 | PR #43 병합: 직접 SQL 접근 분리. 격리 시험에서 SQL 경계·롤백·사용자/매장 범위·기존 API 계약 확인. |
| 확인 범위·한계 | 모든 SQL이 하나의 파일에 존재한다는 뜻은 아니다. 라우터에 데이터 접근이 과도하게 섞이지 않도록 분리한 것이 근거다. |
| 평가 시 설명·시연 | 채팅의 `save_chat` 호출과 `ChatStore.save` 저장 코드를 나란히 열어 설명한다. |
| 코드·문서 근거 | [repositories.py:8–51](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/a8c29dfa702a566dfc0039d670d653b4fd975807/src/backend/chatbot/repositories.py#L8-L51) · [repositories.py:75–249](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/a8c29dfa702a566dfc0039d670d653b4fd975807/src/backend/chatbot/repositories.py#L75-L249) · [store.py:120–147](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/a8c29dfa702a566dfc0039d670d653b4fd975807/src/backend/chatbot/store.py#L120-L147) |
| 시험 자료 | [test_evaluation_repository_boundaries.py:20–44](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/a8c29dfa702a566dfc0039d670d653b4fd975807/tests/test_evaluation_repository_boundaries.py#L20-L44) · [test_evaluation_repository_boundaries.py:46–91](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/a8c29dfa702a566dfc0039d670d653b4fd975807/tests/test_evaluation_repository_boundaries.py#L46-L91) · [test_evaluation_repository_boundaries.py:92–149](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/a8c29dfa702a566dfc0039d670d653b4fd975807/tests/test_evaluation_repository_boundaries.py#L92-L149) · [PR #43](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/pull/43) |

---

##### 2.6 환경 변수를 이용한 민감정보 보호 (EV13)

- [ ] 민감정보(API 키 등)가 코드에 하드코딩되어 있지 않다(환경 변수 기반).

**사전 판정: 충족**

**서술형 설명**

실제 API 인증 키를 소스코드에 직접 적는 것(하드코딩)은 저장소 공유 시 유출 위험이 있다. 실행 환경의 별도 설정값인 환경 변수(Environment Variable)를 사용하여 키와 소스를 분리한다.

**처리 흐름도**

```mermaid
flowchart LR
    A["실행 환경: AI_API_KEY"] --> B["settings.py"]
    B --> C["서버 provider.py"]
    C --> D["외부 AI API 인증"]
```

**구현 및 평가 근거**

| 구분 | 확인 내용 |
|---|---|
| 구현 근거 | `settings.py`가 `AI_API_KEY` 등을 읽고 `provider.py`에서 요청 인증에 사용한다. 모의 시험의 `offline-fixture`는 실제 유료 키가 아니다. |
| 검증 결과 | 고정 소스의 키 로딩·서버 사용 경로와 배포 환경 변수 이름 확인. |
| 확인 범위·한계 | 실제 키 값을 열람·출력하지 않았으며 Git 전체 과거 커밋의 비밀정보 전수 검사 결과는 아니다. |
| 평가 시 설명·시연 | 설정 변수 이름과 코드만 보여 주고 실제 키는 가린다. |
| 코드·문서 근거 | [settings.py:12–34](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/a8c29dfa702a566dfc0039d670d653b4fd975807/src/backend/chatbot/settings.py#L12-L34) · [settings.py:72–107](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/a8c29dfa702a566dfc0039d670d653b4fd975807/src/backend/chatbot/settings.py#L72-L107) · [provider.py:57–92](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/a8c29dfa702a566dfc0039d670d653b4fd975807/src/backend/chatbot/provider.py#L57-L92) |

---

##### 2.7 환경 변수 예시와 Git 제외 설정 (EV14)

- [ ] .env 예시 제공 및 .gitignore 적용으로 민감정보가 저장소에 노출되지 않는다.

**사전 판정: 충족**

**서술형 설명**

새로운 개발자에게 설정 방법은 알려 주되 실제 비밀값은 공유하지 않아야 한다. 예시 환경 파일은 저장소에 남기고 실제 환경 파일은 Git 추적에서 제외한다.

**처리 흐름도**

```mermaid
flowchart LR
    A["환경 파일"] --> B[".env.example: 설정 예시"]
    B --> C["Git에 공유"]
    A --> D[".env: 실제 설정값"]
    D --> E[".gitignore: 추적 제외"]
```

**구현 및 평가 근거**

| 구분 | 확인 내용 |
|---|---|
| 구현 근거 | `.env.example`: 설정 항목 안내. `.gitignore`: 실제 환경 파일 등 버전 관리 제외. |
| 검증 결과 | 고정 배포 커밋에서 두 파일 존재 및 실제 `.env` 추적 파일 없음 확인. |
| 확인 범위·한계 | `.gitignore`는 이미 커밋된 비밀값을 자동 삭제하지 않는다. 과거 이력 전체 비밀 검사는 완료로 표시하지 않는다. |
| 평가 시 설명·시연 | 두 파일의 예시와 제외 규칙을 보여 주고 실제 `.env` 값은 공개하지 않는다. |
| 코드·문서 근거 | [.env.example:1–22](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/a8c29dfa702a566dfc0039d670d653b4fd975807/.env.example#L1-L22) · [.gitignore:1–7](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/a8c29dfa702a566dfc0039d670d653b4fd975807/.gitignore#L1-L7) |

---

##### 2.8 브랜치 및 PR 병합 이력 (EV15)

- [ ] PR 기반 머지 기록이 존재하고, 작업 브랜치 흐름이 확인된다.

**사전 판정: 충족**

**서술형 설명**

작업 브랜치(Branch)에서 수정한 후 병합 요청(Pull Request, PR)으로 변경 내역과 시험 결과를 검토하고 병합한다. 이 과정을 기록하면 언제 어떤 기능이 합쳐졌는지 추적할 수 있다.

**처리 흐름도**

```mermaid
flowchart LR
    A["기능 작업 브랜치"] --> B["PR: 변경·시험 검토"]
    B --> C["승인 후 병합"]
    C --> D["승인된 배포: 별도 단계"]
```

**구현 및 평가 근거**

| 구분 | 확인 내용 |
|---|---|
| 구현 근거 | PR #26 초기 제품 병합, #43 DB 접근 개선, #45 AI 대체 응답, #48 제품·main 통합 이력이 존재한다. |
| 검증 결과 | #45 병합 소스 `a8c29dfa...`와 확인 당시 Railway 배포 커밋 일치. #48 통합 커밋 `4edc6fa9...` 병합 확인. |
| 확인 범위·한계 | 미병합 후보는 완료된 제품 이력으로 계산하지 않는다. 병합은 자동으로 배포됐다는 뜻이 아니다. |
| 평가 시 설명·시연 | GitHub PR #43 또는 #45의 변경 파일·시험 결과·병합 커밋을 보여 준다. |
| 코드·문서 근거 | [PR #26](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/pull/26) · [#43](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/pull/43) · [#45](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/pull/45) |

---

#### 3. 설계 원리 및 기술 이해도 평가 (7문항)

##### 3.1 REST 방식의 API 설계 (EV16)

- [ ] REST 관점에서 API가 목적에 맞는 엔드포인트/메서드로 설계되어 있다(일관성/예측 가능성).

**사전 판정: 충족**

**서술형 설명**

자원 중심 웹 API 설계 방식(Representational State Transfer, REST)은 주소와 HTTP 요청 방법의 의미를 함께 사용한다. GET은 자료 조회, POST는 새 상담 처리와 같이 목적을 나누면 이용자가 동작을 예측하기 쉽다.

**처리 흐름도**

```mermaid
flowchart LR
    A["대화 관련 요청"] --> B["GET /api/me/chats"]
    B --> C["기존 기록 읽기"]
    A --> D["POST /api/chat"]
    D --> E["새 질문 처리·기록 생성"]
```

**구현 및 평가 근거**

| 구분 | 확인 내용 |
|---|---|
| 구현 근거 | `GET /api/me/chats`: 내 기록 조회. `POST /api/chat`: 질문·응답 처리 및 저장. 회원등록과 로그인도 별도 POST 경로. |
| 검증 결과 | 격리 API 등록·계약 시험. 12월 18일 운영에서 관리자 API 목록·대화 조회·채팅 처리 200 기록 확인. |
| 확인 범위·한계 | 인증처럼 명령 성격을 가진 API도 있다. 모든 주소가 엄격한 자원명 중심 REST 형식이라는 주장은 하지 않는다. |
| 평가 시 설명·시연 | 관리자 API 목록에서 두 메서드와 수행하는 작업을 설명한다. |
| 코드·문서 근거 | [app.py:262–336](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/a8c29dfa702a566dfc0039d670d653b4fd975807/src/backend/chatbot/app.py#L262-L336) · [app.py:398–406](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/a8c29dfa702a566dfc0039d670d653b4fd975807/src/backend/chatbot/app.py#L398-L406) · [app.py:443–535](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/a8c29dfa702a566dfc0039d670d653b4fd975807/src/backend/chatbot/app.py#L443-L535) · [api_catalog.py:232–331](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/a8c29dfa702a566dfc0039d670d653b4fd975807/src/backend/chatbot/api_catalog.py#L232-L331) |
| 시험 자료 | [test_api_catalog.py:23–58](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/a8c29dfa702a566dfc0039d670d653b4fd975807/tests/test_api_catalog.py#L23-L58) |

---

##### 3.2 인증·인가와 비로그인 접근 제한 (EV17)

- [ ] 인증/인가가 “왜 필요한지”가 서비스 흐름에 반영되어 있다(비로그인 접근 제한 근거가 동작으로 확인).

**사전 판정: 충족**

**서술형 설명**

인증(Authentication)은 사용자가 누구인지 확인하고, 인가(Authorization)는 확인된 사용자에게 어떤 기능과 데이터 접근을 허용할지 판단한다. 화면 메뉴를 숨기는 것뿐 아니라 서버에서 권한을 검증해야 한다.

**처리 흐름도**

```mermaid
flowchart LR
    A["보호 기능 요청"] --> B{"로그인 확인?"}
    B -->|아니오| C["401: 접근 거부"]
    B -->|예| D{"권한·범위 허용?"}
    D -->|아니오| E["권한 거부"]
    D -->|예| F["허용 기능·데이터"]
```

**구현 및 평가 근거**

| 구분 | 확인 내용 |
|---|---|
| 구현 근거 | 세션 인증, 사용자·매장 범위 조건, 역할 및 승인 상태 검사를 서버에서 적용한다. |
| 검증 결과 | 격리 시험에서 비로그인 보호 API 401 및 사용자별 기록 분리 검증. 실제 12월 18일 로그인 전 세션 401, 인증된 최고관리자 API 목록 200. |
| 확인 범위·한계 | 다른 사람의 운영 대화 원문은 조회하지 않았고 최신 고객 전체 시연은 1.2와 구분한다. |
| 평가 시 설명·시연 | 로그인 전 접근 제한과 승인된 권한으로 가능한 기능을 비교한다. |
| 코드·문서 근거 | [auth.py:61–74](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/a8c29dfa702a566dfc0039d670d653b4fd975807/src/backend/chatbot/auth.py#L61-L74) · [app.py:124–190](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/a8c29dfa702a566dfc0039d670d653b4fd975807/src/backend/chatbot/app.py#L124-L190) · [app.py:398–406](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/a8c29dfa702a566dfc0039d670d653b4fd975807/src/backend/chatbot/app.py#L398-L406) · [app.py:443–475](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/a8c29dfa702a566dfc0039d670d653b4fd975807/src/backend/chatbot/app.py#L443-L475) |
| 시험 자료 | [test_app.py:89–109](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/a8c29dfa702a566dfc0039d670d653b4fd975807/tests/test_app.py#L89-L109) · [test_app.py:124–144](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/a8c29dfa702a566dfc0039d670d653b4fd975807/tests/test_app.py#L124-L144) |

---

##### 3.3 서버에서 AI API 호출 및 키 보호 (EV18)

- [ ] AI API 호출이 서버에서 수행되어 클라이언트에 키가 노출되지 않는다.

**사전 판정: 충족**

**서술형 설명**

브라우저가 외부 AI에 직접 인증 키를 보내면 이용자가 키를 볼 수 있다. 따라서 브라우저는 자체 서버에 질문만 전달하고 서버가 외부 AI에게 인증 정보를 붙여 요청한다.

**처리 흐름도**

```mermaid
flowchart LR
    A["브라우저: 질문만 전달"] --> B["자체 챗봇 API"]
    B --> C["서버: 인증 키 사용"]
    C --> D["외부 AI API"]
    D --> B
    B --> E["브라우저: 상담 결과"]
```

**구현 및 평가 근거**

| 구분 | 확인 내용 |
|---|---|
| 구현 근거 | `app.py`에서 AI 클라이언트를 구성하고 `provider.py`의 `AsyncProvider`가 서버 측 인증 헤더로 외부 서비스와 통신한다. |
| 검증 결과 | 격리 외부 통신 모의 시험에서 인증 헤더와 응답 계약 확인. 브라우저 소스와 서버 통신 경로 대조. |
| 확인 범위·한계 | 실제 키 값을 공개하거나 브라우저에서 비밀값을 새로 수집하지 않았다. 최신 실제 AI 전체 시연은 1.2와 구분한다. |
| 평가 시 설명·시연 | 브라우저 요청 코드와 `AsyncProvider`의 호출 코드를 보여 주되 키 내용은 가린다. |
| 코드·문서 근거 | [chat.js:30–64](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/a8c29dfa702a566dfc0039d670d653b4fd975807/src/frontend/chat.js#L30-L64) · [app.py:91–120](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/a8c29dfa702a566dfc0039d670d653b4fd975807/src/backend/chatbot/app.py#L91-L120) · [provider.py:57–92](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/a8c29dfa702a566dfc0039d670d653b4fd975807/src/backend/chatbot/provider.py#L57-L92) |
| 시험 자료 | [test_app.py:268–293](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/a8c29dfa702a566dfc0039d670d653b4fd975807/tests/test_app.py#L268-L293) |

---

##### 3.4 AI 호출 실패·지연 대응 정책 (EV19)

- [ ] AI 호출 실패/지연을 고려한 정책이 코드/동작으로 확인된다(타임아웃, 예외 처리, 사용자 안내).

**사전 판정: 충족**

**서술형 설명**

외부 AI가 느리거나 사용할 수 없을 때 얼마 동안 기다리고 어떤 응답을 보낼지를 미리 결정해야 한다. 무한 대기를 막고 사용자에게 상황을 알리며 반복 호출로 인한 비용도 제한한다.

**처리 흐름도**

```mermaid
flowchart LR
    A["AI 공급자 요청"] --> B{"정상 응답?"}
    B -->|예| C["AI 응답"]
    B -->|실패·지연| D{"대체 정책 허용?"}
    D -->|예| E["공개 정보 자동 안내"]
    D -->|아니오| F["상태 코드·메시지"]
```

**구현 및 평가 근거**

| 구분 | 확인 내용 |
|---|---|
| 구현 근거 | 설정의 시간 제한, `provider.py`의 429 호출 제한·통신·시간 초과 구분, 자동 대체 정책 및 호출 한도 적용. 실패 요청을 무조건 자동 재호출하지 않는다. |
| 검증 결과 | 격리 시험에서 실패·시간 초과·키 누락·한도 제한·후속 복구·호출 횟수 제한 확인. 이전 실제 배포 502 기록. |
| 확인 범위·한계 | 최신 운영 설정 변경 또는 고의 장애 시험은 하지 않았다. 자동 안내와 실제 AI 응답은 구분한다. |
| 평가 시 설명·시연 | 시간 제한 → 예외 처리 → 대체 정책 → 사용자 표시 순서로 설명한다. |
| 코드·문서 근거 | [settings.py:43–69](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/a8c29dfa702a566dfc0039d670d653b4fd975807/src/backend/chatbot/settings.py#L43-L69) · [provider.py:57–92](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/a8c29dfa702a566dfc0039d670d653b4fd975807/src/backend/chatbot/provider.py#L57-L92) · [app.py:475–533](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/a8c29dfa702a566dfc0039d670d653b4fd975807/src/backend/chatbot/app.py#L475-L533) · [chat.js:108–153](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/a8c29dfa702a566dfc0039d670d653b4fd975807/src/frontend/chat.js#L108-L153) |
| 시험 자료 | [test_ai_fallback.py:63–143](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/a8c29dfa702a566dfc0039d670d653b4fd975807/tests/test_ai_fallback.py#L63-L143) · [test_live_guard.py:53–97](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/a8c29dfa702a566dfc0039d670d653b4fd975807/tests/test_live_guard.py#L53-L97) |

---

##### 3.5 대화 로그 저장 목적과 활용 (EV20)

- [ ] 대화 로그를 왜 저장하는지(추적/운영/개선) 목적이 문서 또는 기능(로그 조회/확인 절차)로 이어진다.

**사전 판정: 충족**

**서술형 설명**

대화 기록을 남기면 고객은 이전 상담을 다시 볼 수 있고, 운영자는 권한 범위에서 문의 처리와 문제를 확인할 수 있다. 상담 자체의 기록과 서비스 오류를 추적하는 운영 사건 로그는 목적이 서로 다르다.

**처리 흐름도**

```mermaid
flowchart LR
    A["상담 완료"] --> B["대화 DB: 질문·답변·시각"]
    B --> C["내 기록 조회: 상담 추적"]
    A --> D["운영 사건 로그"]
    D --> E["운영 문제 추적"]
```

**구현 및 평가 근거**

| 구분 | 확인 내용 |
|---|---|
| 구현 근거 | `docs/service.md`에 기록 목적 명시. `chats`, `GET /api/me/chats` 및 내 기록 화면을 통해 저장 목적을 기능으로 연결한다. |
| 검증 결과 | 격리 저장·재시작·사용자 분리 확인. 12월 17일 및 18일 운영 내 기록 조회 API 200. |
| 확인 범위·한계 | 운영자가 모든 사용자 원문을 무제한 볼 수 있다는 증거는 아니다. 개인정보와 데이터 조회 권한을 구분한다. |
| 평가 시 설명·시연 | 내 기록 화면 및 서비스 기술 문서와 별도 운영 로그의 차이를 설명한다. |
| 코드·문서 근거 | [service.md:1–4](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/a8c29dfa702a566dfc0039d670d653b4fd975807/docs/service.md#L1-L4) · [app.py:398–406](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/a8c29dfa702a566dfc0039d670d653b4fd975807/src/backend/chatbot/app.py#L398-L406) · [store.py:120–147](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/a8c29dfa702a566dfc0039d670d653b4fd975807/src/backend/chatbot/store.py#L120-L147) · [chat.js:279–285](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/a8c29dfa702a566dfc0039d670d653b4fd975807/src/frontend/chat.js#L279-L285) |
| 시험 자료 | [test_app.py:124–144](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/a8c29dfa702a566dfc0039d670d653b4fd975807/tests/test_app.py#L124-L144) |

---

##### 3.6 요청·AI·DB 사건 로그와 원인 추적 (EV21)

- [ ] 로그에 “운영 추적에 필요한 사건(요청/AI/DB)”이 남아, 문제 발생 시 원인 추적이 가능하다.

**사전 판정: 충족**

**서술형 설명**

운영 로그(Log)는 서버에서 발생한 사건을 기록한다. 같은 요청 ID로 AI 호출과 DB 저장을 연결하면 어느 처리 단계에서 문제가 발생했는지 구분할 수 있다.

**처리 흐름도**

```mermaid
flowchart LR
    A["request_received"] --> B["ai_call_start"]
    B --> C{"AI 결과"}
    C -->|성공| D["ai_call_success"]
    C -->|실패| E["ai_call_failure"]
    E --> J{"자동 대체 허용?"}
    J -->|예| K["자동 응답"]
    J -->|아니오| L["오류 응답"]
    D --> F{"DB 저장 결과"}
    K --> F
    F -->|성공| G["db_save_success"]
    F -->|실패| H["db_save_failure"]
    G --> I["request_finished"]
    H --> I
    L --> I
```

**구현 및 평가 근거**

| 구분 | 확인 내용 |
|---|---|
| 구현 근거 | 공통 요청 처리의 Request ID, `event` 함수의 요청·AI·DB·종료 사건 기록. 상담 본문이나 인증 키 자체를 운영 로그로 남기려는 설계가 아니다. |
| 검증 결과 | 12월 17일 이전 실제 AI 성공·DB 저장·별도 AI 실패 확인. 12월 18일 1.2의 4건에서도 동일 요청 ID의 AI 시작·성공·DB 저장 성공 확인. |
| 확인 범위·한계 | 기존 25명·50명 동시 부하 조건에서 503 네 건 발생 후 재실행은 성공했으나 원인은 미확정. PR #55 오류 구분은 당시 미배포 후보. |
| 평가 시 설명·시연 | Railway 로그에서 요청 ID를 일부 가린 뒤 사건을 시간순으로 비교하고 AI 구간과 DB 구간을 구분한다. |
| 코드·문서 근거 | [app.py:73–88](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/a8c29dfa702a566dfc0039d670d653b4fd975807/src/backend/chatbot/app.py#L73-L88) · [app.py:124–190](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/a8c29dfa702a566dfc0039d670d653b4fd975807/src/backend/chatbot/app.py#L124-L190) · [app.py:497–528](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/a8c29dfa702a566dfc0039d670d653b4fd975807/src/backend/chatbot/app.py#L497-L528) |

---

##### 3.7 협업 산출물과 실제 Git 이력 (EV22)

- [ ] 협업 산출물(문서의 역할/작업 요약)이 Git 이력(커밋/PR)과 크게 모순되지 않는다.

**사전 판정: 부분 충족**

**서술형 설명**

역할 목록만 작성했다고 협업이 증명되는 것은 아니다. 실제 맡은 작업과 변경 파일, 시험 기록, 커밋·PR을 연결해야 누가 무엇을 수행했는지 확인할 수 있다.

**처리 흐름도**

```mermaid
flowchart LR
    A["team.json: 역할 정의"] --> B["tasks.json: 작업·증거"]
    B --> C["progress.md: 진행 기록"]
    B --> D["Git: 커밋·PR"]
    C --> E["기여 대조"]
    D --> E
```

**구현 및 평가 근거**

| 구분 | 확인 내용 |
|---|---|
| 구현 근거 | `harness/team.json`(역할), `harness/tasks.json`(작업·증거), `docs/progress.md`(상태), 실제 Git 이력. PR #43 DB 접근, #45 자동 응답, #48 통합에 대응한다. |
| 검증 결과 | 논리적 AI 역할·작업 증거와 PR #26, #43, #45, #48 실제 병합 확인. |
| 확인 범위·한계 | 일부 문서는 이전 개발 시점 상태이며 실제 사람 팀원별 수행 내역과 커밋·PR의 일대일 연결 자료가 부족하다. AI의 논리적 역할을 별개 사람 팀원으로 계산하지 않는다. |
| 평가 시 설명·시연 | 본인 또는 실제 팀원별 담당 역할과 해당 변경·시험·PR을 사실에 맞게 확인해 설명한다. |
| 코드·문서 근거 | [team.json](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/a8c29dfa702a566dfc0039d670d653b4fd975807/harness/team.json) · [tasks.json](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/a8c29dfa702a566dfc0039d670d653b4fd975807/harness/tasks.json) · [progress.md](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/a8c29dfa702a566dfc0039d670d653b4fd975807/docs/progress.md) · [PR #26](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/pull/26) · [#28](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/pull/28) · [#32](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/pull/32) · [#39](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/pull/39) · [#43](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/pull/43) · [#45](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/pull/45) |

---

**종합 판단:** 서비스 기능 6/7, 소스코드 구조 8/8, 설계 원리 6/7의 사전 판정을 유지한다. 1.2와 3.7은 보완 증거가 확보되기 전까지 부분 충족으로 남긴다. 아래에는 기존의 상세 검증표와 실제 운영 확인 기록을 원래 내용대로 보존한다.

### 22문항 실제 구현·웹 서비스 검증 (2026-12-18 KST)

**사전 자가 검증 결과: 20/22 충족(90.9%), 2/22 부분 충족, 확인된 미충족 0개.** 공식 합격 판정 또는 배점이 아니다. 위 OCR 원문 체크리스트를 그대로 보존하고, 아래 EV01~EV22를 같은 순서로 대응한다. 기존 47개 내부 추적표와는 별도 집계다.

| 평가 영역 | 문항 수 | 충족 | 부분 충족 | 미충족 |
|---|---:|---:|---:|---:|
| 서비스 기능 및 동작 | 7 | 6 | 1 | 0 |
| 소스코드 구조 및 구현 | 8 | 8 | 0 | 0 |
| 설계 원리 및 기술 이해도 | 7 | 6 | 1 | 0 |
| **합계** | **22** | **20** | **2** | **0** |

#### 검증 기준과 증거

- **충족**: 해당 기능이 실제 구현되고 동일 소스의 관련 자동 시험 또는 실제 운영 증거로 뒷받침됨. 단, 모든 항목을 최신 웹에서 직접 재실행했다는 뜻은 아니다.
- **부분 충족**: 구현 또는 증거 일부가 확인되지만 최신 실서비스 전 과정 또는 협업 귀속에 중요한 확인 자료가 부족함. **미충족**: 요구 기능이 없거나 실패한 것이 확인됨.
- 검증 대상은 기본 브랜치(main)의 안내 문서와 구별되는 배포용 제품 브랜치 [mission/b7-1-dev-20261212-01](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/tree/mission/b7-1-dev-20261212-01) 및 [고정 소스 커밋 `a8c29dfa702a566dfc0039d670d653b4fd975807`](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/commit/a8c29dfa702a566dfc0039d670d653b4fd975807)이다. 아래 코드 링크는 모두 이 커밋에 고정했다.
- [실제 웹 서비스](https://b7-1-chatbot-staging.up.railway.app/) — Railway staging 배포 `df528d66-932b-490e-b020-35a895789be6`, 상태 SUCCESS/온라인 1/1, 실제 배포 메타데이터의 소스 커밋이 위와 일치. 확인 당시 자동 배포 차단 상태 및 기존 볼륨 `/app/data` 유지.
- [PR #45](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/pull/45)의 검증 후보 `37fba011e7f0801363bb17def9130d8fdff9200c`와 배포 소스의 Git 트리 해시가 `8333ef7622d76cad52e4ceeb8d419a2b23c40208`로 일치한다. [GitHub Actions 전체 검증](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/actions/runs/50163116675) 및 [정책 검증](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/actions/runs/50163116587) 11개 작업 모두 성공. [회귀 시험 로그](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/actions/runs/50163116675/job/154691109881) 148개 시험 OK, 하네스(검증 체계) 39/39, 정책 27/27 및 [컨테이너·볼륨 재기동](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/actions/runs/50163116675/job/154691109462) 통과. 관련 자동 시험은 격리 환경 결과이며 이번에 다시 실행한 시험이 아니다. PR #45의 별도 Codex Cloud 독립 검증은 사용자 승인으로 생략했으므로 독립 PASS가 아니다.

#### 1~22번 항목별 검증표

| ID | 평가 핵심 | 판정 | 실제 소스 코드 근거 | 시험·웹 서비스 근거 및 한계 |
|---|---|---|---|---|
| EV01 | 웹 질문 입력·응답 표시 | **충족** | [chat.html:100–104](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/a8c29dfa702a566dfc0039d670d653b4fd975807/src/frontend/chat.html#L100-L104) 질문 입력창·전송 버튼, [chat.js:438–476](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/a8c29dfa702a566dfc0039d670d653b4fd975807/src/frontend/chat.js#L438-L476) 질문 전송 후 화면 갱신, [chat.js:182–207](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/a8c29dfa702a566dfc0039d670d653b4fd975807/src/frontend/chat.js#L182-L207) 응답 표시. | [test_ai_fallback_browser.py:56–85](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/a8c29dfa702a566dfc0039d670d653b4fd975807/tests/test_ai_fallback_browser.py#L56-L85) 자동 응답/AI 응답 표시·새로고침 확인(격리 시험). 12/13 실제 웹 기록도 참조. 최신 고객 화면 전송은 이번에 미실시. |
| EV02 | 질문 → 서버 → AI API → 응답 | **부분 충족** | [chat.js:438–476](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/a8c29dfa702a566dfc0039d670d653b4fd975807/src/frontend/chat.js#L438-L476) → [app.py:443–535](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/a8c29dfa702a566dfc0039d670d653b4fd975807/src/backend/chatbot/app.py#L443-L535) → [provider.py:57–92](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/a8c29dfa702a566dfc0039d670d653b4fd975807/src/backend/chatbot/provider.py#L57-L92) → 응답 저장·화면 출력. | [test_live_transport.py:88–136](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/a8c29dfa702a566dfc0039d670d653b4fd975807/tests/test_live_transport.py#L88-L136) 격리 HTTPS 연동 통과. 12/17 이전 배포에서 실제 AI 성공·DB 저장·HTTP 200 확인. 최신 배포는 정상 기동하나 고객 로그인 확보 실패로 실제 AI 호출·화면 출력 전 과정을 새로 검증하지 못함. |
| EV03 | 질문·응답 DB 저장 및 추적 | **충족** | [store.py:25–31](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/a8c29dfa702a566dfc0039d670d653b4fd975807/src/backend/chatbot/store.py#L25-L31) `chats`: 사용자 ID, 생성 시간, 질문, 응답. [store.py:162–177](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/a8c29dfa702a566dfc0039d670d653b4fd975807/src/backend/chatbot/store.py#L162-L177) 저장 및 UTC 시간. [app.py:513–533](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/a8c29dfa702a566dfc0039d670d653b4fd975807/src/backend/chatbot/app.py#L513-L533) 응답 저장 후 반환. | [test_app.py:124–144](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/a8c29dfa702a566dfc0039d670d653b4fd975807/tests/test_app.py#L124-L144) 사용자별 저장·재기동 후 유지·시간 확인. 12/17 실제 DB 저장 성공 이벤트 확인; 이번 신규 DB 행 생성/직접 SQL 조회는 하지 않음. |
| EV04 | 사용자별 대화 로그 조회 | **충족** | [app.py:398–406](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/a8c29dfa702a566dfc0039d670d653b4fd975807/src/backend/chatbot/app.py#L398-L406) `GET /api/me/chats` 인증 및 사용자 범위 적용, [store.py:120–147](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/a8c29dfa702a566dfc0039d670d653b4fd975807/src/backend/chatbot/store.py#L120-L147) 해당 사용자 기록 조회, [chat.js:279–285](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/a8c29dfa702a566dfc0039d670d653b4fd975807/src/frontend/chat.js#L279-L285) 내 기록 표시. | [test_app.py:124–144](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/a8c29dfa702a566dfc0039d670d653b4fd975807/tests/test_app.py#L124-L144) 두 사용자 기록 분리 확인. 12/17 이전 배포 `GET /api/me/chats` 200 관측. 이번 고객 계정 기록은 직접 열지 못함. |
| EV05 | AI 실패·타임아웃에도 서비스 지속 | **충족** | [provider.py:57–92](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/a8c29dfa702a566dfc0039d670d653b4fd975807/src/backend/chatbot/provider.py#L57-L92) 타임아웃 및 제공자 오류 변환; [app.py:475–533](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/a8c29dfa702a566dfc0039d670d653b4fd975807/src/backend/chatbot/app.py#L475-L533) 예외 처리 및 조건부 자동 대체 응답 경로. | [test_app.py:146–163](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/a8c29dfa702a566dfc0039d670d653b4fd975807/tests/test_app.py#L146-L163), [test_ai_fallback.py:63–143](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/a8c29dfa702a566dfc0039d670d653b4fd975807/tests/test_ai_fallback.py#L63-L143) 실패·시간 초과·후속 정상 처리 또는 대체 응답 검증. 12/17 실제 502 및 AI 실패 로그 확인. 최신 배포에서 장애를 인위적으로 만들지 않음. |
| EV06 | 오류 메시지·상태코드 안내 | **충족** | [app.py:124–190](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/a8c29dfa702a566dfc0039d670d653b4fd975807/src/backend/chatbot/app.py#L124-L190) 인증/입력/DB 오류, [app.py:475–533](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/a8c29dfa702a566dfc0039d670d653b4fd975807/src/backend/chatbot/app.py#L475-L533) AI 오류 처리, [chat.js:108–153](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/a8c29dfa702a566dfc0039d670d653b4fd975807/src/frontend/chat.js#L108-L153) 사용자 메시지 및 요청 ID. | [test_browser.py:110–149](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/a8c29dfa702a566dfc0039d670d653b4fd975807/tests/test_browser.py#L110-L149) 시간 초과 안내, [test_ai_fallback_browser.py:56–85](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/a8c29dfa702a566dfc0039d670d653b4fd975807/tests/test_ai_fallback_browser.py#L56-L85) 대체 응답 라벨. 최신 실제 인증 API 401, 이전 채팅 502 확인. 최신 고객 오류 화면은 미재현. |
| EV07 | 사용자 입력 검증 | **충족** | [app.py:59–64](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/a8c29dfa702a566dfc0039d670d653b4fd975807/src/backend/chatbot/app.py#L59-L64) 질문 길이 1~2,000자, [app.py:443–475](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/a8c29dfa702a566dfc0039d670d653b4fd975807/src/backend/chatbot/app.py#L443-L475) 공백 제거·검사, [chat.html:100–104](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/a8c29dfa702a566dfc0039d670d653b4fd975807/src/frontend/chat.html#L100-L104) 필수 입력·최대 길이. | [test_app.py:89–109](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/a8c29dfa702a566dfc0039d670d653b4fd975807/tests/test_app.py#L89-L109) 빈 입력·공백·초과 길이·추가 필드 거부(422) 확인. 실서비스에서는 유효하지 않은 채팅 전송을 별도로 하지 않음. |
| EV08 | FastAPI 역할별 프로젝트 구조 | **충족** | [app.py:91–120](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/a8c29dfa702a566dfc0039d670d653b4fd975807/src/backend/chatbot/app.py#L91-L120) 앱 구성, [app.py:537–541](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/a8c29dfa702a566dfc0039d670d653b4fd975807/src/backend/chatbot/app.py#L537-L541) 라우터 등록; [auth.py:12–81](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/a8c29dfa702a566dfc0039d670d653b4fd975807/src/backend/chatbot/auth.py#L12-L81) 인증, [provider.py:57–92](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/a8c29dfa702a566dfc0039d670d653b4fd975807/src/backend/chatbot/provider.py#L57-L92) AI, [store.py:120–147](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/a8c29dfa702a566dfc0039d670d653b4fd975807/src/backend/chatbot/store.py#L120-L147) DB, [repositories.py:8–51](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/a8c29dfa702a566dfc0039d670d653b4fd975807/src/backend/chatbot/repositories.py#L8-L51) 데이터 접근 계층. | 최신 배포 커밋의 실제 파일별 책임을 확인. 앱의 148개 회귀 시험 성공. |
| EV09 | 목적에 맞는 API 라우트 분리 | **충족** | [app.py:262–336](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/a8c29dfa702a566dfc0039d670d653b4fd975807/src/backend/chatbot/app.py#L262-L336) 인증·세션·내 정보, [app.py:398–406](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/a8c29dfa702a566dfc0039d670d653b4fd975807/src/backend/chatbot/app.py#L398-L406) 기록, [app.py:443–535](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/a8c29dfa702a566dfc0039d670d653b4fd975807/src/backend/chatbot/app.py#L443-L535) 대화, [app.py:537–541](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/a8c29dfa702a566dfc0039d670d653b4fd975807/src/backend/chatbot/app.py#L537-L541) 매장·관리·회원 등 등록. | [test_api_catalog.py:23–58](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/a8c29dfa702a566dfc0039d670d653b4fd975807/tests/test_api_catalog.py#L23-L58) 실제 등록 라우트와 목록 계약 검증. 최신 관리자 API 목록 화면에서 36개 작업/32개 주소, 6개 범주 확인. 주요 인증·대화 라우트는 app.py에 함께 있으나 경로·기능별로 분리됨. |
| EV10 | 요청·응답 스키마 및 형식 일관성 | **충족** | [app.py:59–64](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/a8c29dfa702a566dfc0039d670d653b4fd975807/src/backend/chatbot/app.py#L59-L64) Pydantic 질문 스키마와 제한, [app.py:73–88](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/a8c29dfa702a566dfc0039d670d653b4fd975807/src/backend/chatbot/app.py#L73-L88) 공통 오류/요청 ID 형식, [app.py:513–533](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/a8c29dfa702a566dfc0039d670d653b4fd975807/src/backend/chatbot/app.py#L513-L533) 대화 응답. | [test_app.py:89–109](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/a8c29dfa702a566dfc0039d670d653b4fd975807/tests/test_app.py#L89-L109) 유효성 검사와 [test_api_catalog.py:23–58](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/a8c29dfa702a566dfc0039d670d653b4fd975807/tests/test_api_catalog.py#L23-L58) API 목록·계약 확인. 모든 응답이 별도 Pydantic 모델로 선언된 것은 아님. |
| EV11 | 인증 로직 분리·재사용 | **충족** | [auth.py:12–81](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/a8c29dfa702a566dfc0039d670d653b4fd975807/src/backend/chatbot/auth.py#L12-L81) 비밀번호 해시·세션·사용자 확인, [browser_sessions.py:10–58](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/a8c29dfa702a566dfc0039d670d653b4fd975807/src/backend/chatbot/browser_sessions.py#L10-L58) 브라우저 세션, [app.py:124–190](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/a8c29dfa702a566dfc0039d670d653b4fd975807/src/backend/chatbot/app.py#L124-L190) 공통 미들웨어. | [test_app.py:89–109](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/a8c29dfa702a566dfc0039d670d653b4fd975807/tests/test_app.py#L89-L109) 미인증 거부와 인증 검증. 최신 실제 로그인 200, 로그인 전 세션 401 관측. |
| EV12 | DB 접근 로직 분리 | **충족** | [repositories.py:8–51](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/a8c29dfa702a566dfc0039d670d653b4fd975807/src/backend/chatbot/repositories.py#L8-L51) 공통 접근 계층, [repositories.py:75–249](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/a8c29dfa702a566dfc0039d670d653b4fd975807/src/backend/chatbot/repositories.py#L75-L249) 조회·수정 함수, [store.py:120–147](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/a8c29dfa702a566dfc0039d670d653b4fd975807/src/backend/chatbot/store.py#L120-L147) 저장소 및 트랜잭션. 라우터는 업무 흐름을 조율함. | [test_evaluation_repository_boundaries.py:20–44](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/a8c29dfa702a566dfc0039d670d653b4fd975807/tests/test_evaluation_repository_boundaries.py#L20-L44) 직접 SQL 접근 경계 검사, [test_evaluation_repository_boundaries.py:46–91](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/a8c29dfa702a566dfc0039d670d653b4fd975807/tests/test_evaluation_repository_boundaries.py#L46-L91) 롤백·범위 검사, [test_evaluation_repository_boundaries.py:92–149](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/a8c29dfa702a566dfc0039d670d653b4fd975807/tests/test_evaluation_repository_boundaries.py#L92-L149) 기존 계약 유지. [PR #43](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/pull/43) 병합으로 이전 부분 충족 항목 개선. 앱에는 트랜잭션 시작 등 일부 직접 제어가 남음. |
| EV13 | 민감정보 하드코딩 방지 | **충족** | [settings.py:12–34](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/a8c29dfa702a566dfc0039d670d653b4fd975807/src/backend/chatbot/settings.py#L12-L34) 기본값, [settings.py:72–107](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/a8c29dfa702a566dfc0039d670d653b4fd975807/src/backend/chatbot/settings.py#L72-L107) 환경 변수 로딩; [provider.py:57–92](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/a8c29dfa702a566dfc0039d670d653b4fd975807/src/backend/chatbot/provider.py#L57-L92) 서버에서 키를 사용. | 최신 배포의 환경 변수 이름과 소스 확인. 소스의 모의용 값은 실제 키가 아님. 키 값 조회·출력 및 전체 Git 과거 이력 비밀정보 스캔은 하지 않음. |
| EV14 | .env 예시·.gitignore | **충족** | [.env.example:1–22](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/a8c29dfa702a566dfc0039d670d653b4fd975807/.env.example#L1-L22) 예시·설정명, [.gitignore:1–7](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/a8c29dfa702a566dfc0039d670d653b4fd975807/.gitignore#L1-L7) 실제 환경 파일 제외. | 최신 배포 코드의 저장소 파일 목록에서 실제 .env 추적 파일 없음 확인. 과거 모든 커밋의 유출 여부까지 보장하지 않음. |
| EV15 | PR 병합·작업 브랜치 | **충족** | [PR #26](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/pull/26) 초기 제품 병합, [#43](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/pull/43) DB 경계 개선, [#45](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/pull/45) 자동 대체 응답. | 실제 GitHub의 병합 상태 확인. PR #45 병합 커밋과 제품 브랜치 HEAD 및 Railway 배포 커밋 일치. 작업 브랜치 → PR → 제품 브랜치 흐름 확인. |
| EV16 | REST API 주소·메서드 설계 | **충족** | [app.py:262–336](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/a8c29dfa702a566dfc0039d670d653b4fd975807/src/backend/chatbot/app.py#L262-L336) 등록·로그인, [app.py:398–406](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/a8c29dfa702a566dfc0039d670d653b4fd975807/src/backend/chatbot/app.py#L398-L406) GET 기록 읽기, [app.py:443–535](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/a8c29dfa702a566dfc0039d670d653b4fd975807/src/backend/chatbot/app.py#L443-L535) POST 채팅 생성. [api_catalog.py:232–331](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/a8c29dfa702a566dfc0039d670d653b4fd975807/src/backend/chatbot/api_catalog.py#L232-L331) API 목록. | [test_api_catalog.py:23–58](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/a8c29dfa702a566dfc0039d670d653b4fd975807/tests/test_api_catalog.py#L23-L58) 라우트 계약 검증. 최신 실서비스 목록 및 GET 상태 조회 200. 로그인 같은 명령형 경로도 목적에 맞게 구분됨. |
| EV17 | 인증·인가 필요성 및 비로그인 차단 | **충족** | [auth.py:61–74](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/a8c29dfa702a566dfc0039d670d653b4fd975807/src/backend/chatbot/auth.py#L61-L74) 승인된 사용자 확인, [app.py:124–190](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/a8c29dfa702a566dfc0039d670d653b4fd975807/src/backend/chatbot/app.py#L124-L190) 인증·세션 정책, [app.py:398–406](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/a8c29dfa702a566dfc0039d670d653b4fd975807/src/backend/chatbot/app.py#L398-L406) 사용자별 대화 접근, [app.py:443–475](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/a8c29dfa702a566dfc0039d670d653b4fd975807/src/backend/chatbot/app.py#L443-L475) 채팅 인증. | [test_app.py:89–109](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/a8c29dfa702a566dfc0039d670d653b4fd975807/tests/test_app.py#L89-L109) 비로그인 보호 경로 거부, [test_app.py:124–144](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/a8c29dfa702a566dfc0039d670d653b4fd975807/tests/test_app.py#L124-L144) 타인 데이터 분리. 실사이트 로그인 전 세션 API 401, 로그인 후 API 목록 200 재확인. |
| EV18 | 서버 AI 호출·클라이언트 키 비노출 | **충족** | [chat.js:30–64](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/a8c29dfa702a566dfc0039d670d653b4fd975807/src/frontend/chat.js#L30-L64) 브라우저는 서비스 API 호출, [app.py:91–120](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/a8c29dfa702a566dfc0039d670d653b4fd975807/src/backend/chatbot/app.py#L91-L120) 서버 제공자 클라이언트 초기화, [provider.py:57–92](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/a8c29dfa702a566dfc0039d670d653b4fd975807/src/backend/chatbot/provider.py#L57-L92) 서버 측 인증 헤더 전송. | [test_app.py:268–293](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/a8c29dfa702a566dfc0039d670d653b4fd975807/tests/test_app.py#L268-L293) 격리 전송에서 서버 키 사용 검증. 키 값을 읽거나 클라이언트로 전송하지 않음. 최신 배포 AI 성공 여부는 EV02와 별개로 미확인. |
| EV19 | AI 실패·지연 대응 정책 | **충족** | [settings.py:43–69](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/a8c29dfa702a566dfc0039d670d653b4fd975807/src/backend/chatbot/settings.py#L43-L69) 타임아웃 범위, [provider.py:57–92](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/a8c29dfa702a566dfc0039d670d653b4fd975807/src/backend/chatbot/provider.py#L57-L92) 실패 유형 처리, [app.py:475–533](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/a8c29dfa702a566dfc0039d670d653b4fd975807/src/backend/chatbot/app.py#L475-L533) 대체 정책 및 응답 출처, [chat.js:108–153](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/a8c29dfa702a566dfc0039d670d653b4fd975807/src/frontend/chat.js#L108-L153) 안내. | [test_ai_fallback.py:63–143](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/a8c29dfa702a566dfc0039d670d653b4fd975807/tests/test_ai_fallback.py#L63-L143) 실패·타임아웃·누락·한도 처리, [test_live_guard.py:53–97](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/a8c29dfa702a566dfc0039d670d653b4fd975807/tests/test_live_guard.py#L53-L97) 비용/호출 제한. 실제 이전 실패 사건 확인. 최신 운영 설정을 바꾸는 장애 시험은 미실시. |
| EV20 | 대화 로그 저장 목적과 확인 기능 | **충족** | [service.md:1–4](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/a8c29dfa702a566dfc0039d670d653b4fd975807/docs/service.md#L1-L4) 운영 추적 및 대화 다시 읽기 목적, [app.py:398–406](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/a8c29dfa702a566dfc0039d670d653b4fd975807/src/backend/chatbot/app.py#L398-L406) 내 기록 조회, [store.py:120–147](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/a8c29dfa702a566dfc0039d670d653b4fd975807/src/backend/chatbot/store.py#L120-L147) 사용자별 조회, [chat.js:279–285](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/a8c29dfa702a566dfc0039d670d653b4fd975807/src/frontend/chat.js#L279-L285) 기록 화면. | [test_app.py:124–144](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/a8c29dfa702a566dfc0039d670d653b4fd975807/tests/test_app.py#L124-L144) 기록 유지·조회 검증. 12/17 조회 200. 운영 추적과 사용자 대화 기록은 구별하며 별도 관리자 운영 로그 화면 완성을 주장하지 않음. |
| EV21 | 요청·AI·DB 운영 사건 기록 | **충족** | [app.py:73–88](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/a8c29dfa702a566dfc0039d670d653b4fd975807/src/backend/chatbot/app.py#L73-L88) 구조화 기록·요청 ID, [app.py:124–190](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/a8c29dfa702a566dfc0039d670d653b4fd975807/src/backend/chatbot/app.py#L124-L190) 요청 및 오류 기록, [app.py:497–528](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/a8c29dfa702a566dfc0039d670d653b4fd975807/src/backend/chatbot/app.py#L497-L528) AI 결과/DB 저장 사건. | 12/17 동일 요청 ID의 `ai_call_start` → `ai_call_success` → `db_save_success`, 별도 `ai_call_failure` 관측. 최신 배포의 로그인/상태 요청 HTTP 로그 확인. 최신 채팅 이벤트를 새로 생성하지 않음. |
| EV22 | 협업 역할·작업 요약과 Git 이력 | **부분 충족** | [team.json](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/a8c29dfa702a566dfc0039d670d653b4fd975807/harness/team.json) 논리적 역할·책임, [tasks.json](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/a8c29dfa702a566dfc0039d670d653b4fd975807/harness/tasks.json) 작업 원장, [progress.md](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/a8c29dfa702a566dfc0039d670d653b4fd975807/docs/progress.md) 진행 기록. 실제 [PR #26](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/pull/26), [#28](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/pull/28), [#32](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/pull/32), [#39](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/pull/39), [#43](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/pull/43), [#45](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/pull/45). | PR의 구현 내용과 역할별 작업 범위는 대체로 대응. 일부 원장과 진행 기록은 이전 경로/시점 기준이며 실제 팀원별 수행·기여 증명과 일대일 대조는 부족. AI 논리 역할을 별도 인간 팀원 또는 독립 실행기로 계산하지 않음. |

#### 실제 운영 확인 기록

아래 시각은 한국 표준시(KST)이다. 공개 문서에는 계정·질문/답변·비밀값·전체 요청 식별자를 기록하지 않는다.

| 증거 | 관측 시각·범위 | 관측 결과 |
|---|---|---|
| 최신 웹 로그인·세션 | 12/18 09:48~09:53 | 미로그인 세션 API 401(인증 필요), 인증 로그인 200, 로그아웃 204. 입력한 시험 계정으로 확인된 역할은 최고관리자이며 고객 권한은 확인하지 못함. |
| 최신 관리자 API 목록 | 12/18 09:52:42 | `GET /api/admin/api-catalog` HTTP 200. 36개 작업, 32개 주소, 6개 범주, 실제 AI 설정 표시 확인. 설정 표시는 AI 공급자 호출 성공 증명이 아님. |
| 최신 준비 상태 | 12/18 09:52:54 | [`GET /readyz`](https://b7-1-chatbot-staging.up.railway.app/readyz) HTTP 200, `{"status":"ready"}`. SQLite 읽기 가능 확인. 신규 대화 저장 증명은 아님. |
| 최신 서버 상태 | 12/18 09:52:58 | [`GET /healthz`](https://b7-1-chatbot-staging.up.railway.app/healthz) HTTP 200, `{"status":"ok"}`. |
| 이전 실제 AI 및 DB 저장 성공 | 12/17 22:29~22:33, 이전 배포 `0972cab7-7703-4d5c-8fc7-216712c5235c` | `GET /api/me/chats` 200, `POST /api/chat` 200. 22:32경 같은 요청 ID의 AI 호출 시작·성공(약 2.36초)·DB 저장 성공이 Railway 기록에 존재함. 최신 배포 성공으로 재해석하지 않음. |
| 이전 실제 AI 장애 | 12/17 22:32~22:33, 이전 배포 `9e63ca16-9d74-4783-8a28-66b8a945547c` | `POST /api/chat` 502 및 `ai_call_failure`/`AI_UNAVAILABLE` 확인. 최신 자동 대체 기능의 운영 재현 증거는 아님. |
| 이전 실제 고객/관리자 웹 | 12/13, 이전 모의 AI 배포 | [b71-live-web-review-20261213.md](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/a8c29dfa702a566dfc0039d670d653b4fd975807/docs/evidence/b71-live-web-review-20261213.md) — 실제 화면·기록 조회 및 수정 이력. 실제 AI 검증으로 계산하지 않음. |

#### 남은 확인과 평가 시연

1. **EV02** — 승인된 고객 시험 계정으로 최신 서비스 로그인, 질문 1회 전송, 화면 응답 출처가 '인공지능 응답'인지 확인, 동일 사용자 내 대화 기록 조회 및 새로고침 후 유지, 동일 요청 ID의 AI 성공과 DB 저장 성공 로그 대조. '자동 응답'만 표시되면 실제 AI 성공으로 판정하지 않는다. 이번에는 사용자가 실제 AI 호출 및 시험 대화 저장 1회를 승인했으나 제공된 로그인으로 최고관리자 역할만 확인되어 **새로운 채팅 전송 0회, 실제 AI 호출 0회, 추가 시험 대화 0건**이다. 고객 UI·최신 DB 신규 행·최신 장애 강제 재현을 완료했다고 주장하지 않는다.
2. **EV22** — 실제 팀원별 담당 업무·작업 내역을 해당 커밋/PR과 연결하고 최신 원장 및 진행 기록을 대조한다. 개인의 구술 답변과 직접 시연 능력은 별도 평가이다.

이 확인은 2026-12-18 시점의 증거를 기준으로 한다. 위쪽에 보존된 과거 릴리스·진행 기록의 날짜와 이번 최신 배포의 날짜를 혼동하지 않는다. 서비스 코드, Railway 설정, 운영 데이터 및 자동 배포 정책을 변경하지 않았다.

## 6. 협업·운영 한계 및 제출 자료

<a id="naito-6"></a>
### 네이토 평가 #6 — 팀 역할 및 개인별 작업 요약 (1인 개발팀)

**팀 구성 변경:** 2026-12-18 사용자 확인 기준, 현재 프로젝트는 **1인 개발팀(사람 개발자 1명)** 이다. 기존 다인 협업 기준으로 평가된 상황과 실제 팀 구성에 차이가 있음을 명시한다. 별도 사람 팀원은 없는 것으로 사용자가 확인했다. 변경 시점의 정확한 날짜와 교육기관의 팀 구성 변경 승인·평가 예외 여부는 확인하지 못했다.

| 실제 참여 구분 | 담당 및 작업 요약 | 확인 근거 |
|---|---|---|
| 프로젝트 책임자 및 1인 개발자 — GitHub 작업 계정 `MetaStudy999` | 문제·대상·시나리오 결정, 기능 및 디자인 요구사항 제시, 평가 피드백 반영 지시, 코드 구조 개선·검증·PR 병합 승인, 결과 확인. 개발 도구와 AI를 활용하여 프로젝트를 관리한다. | 1인 개발팀이라는 사용자 확인 및 아래 PR 8건의 생성 계정 `MetaStudy999`. 해당 계정의 [main 커밋 기록](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/commits/main/)과 [전체 PR](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/pulls?q=is%3Apr)으로 증빙. |
| ChatGPT 개발 보조 | 요구사항·설계 정리, 코드·문서 수정, 모의 시험·검증, PR 생성 등 사용자 지시 범위의 작업 지원. | [AI 팀 구성](harness/team.json), [작업별 원장](harness/tasks.json), [실행 기록](harness/RECORDS.md). |
| Codex Cloud 독립 품질검증 역할 | 독립 검증 필요 시 배정되는 역할. 실제 실행이 없는 검증을 통과한 것으로 계산하지 않음. | [독립 검증 보고서](docs/evaluation/external-verification.md), [분할 검증 기록](harness/records/B71-APP-SPLIT-MAIN-20261218.md). |

**AI 개발 보조 역할 분담:** 아래는 저장소의 기존 11개 역할(A00~A10)을 읽기 쉽게 요약한 것이다. **실제 11명의 사람이 작업했다는 뜻이 아니다.** 단일 개발팀에서 역할별로 업무를 나누어 사용하는 개발·검증 체계다.

| 역할 ID | 담당 역할 | 담당 업무·작업 ID | 수행 구분 |
|---|---|---|---|
| A00 | ChatGPT 개발 총괄 | 요구사항·승인 범위·인수 기준 관리 | ChatGPT 논리 역할 |
| A01 | ChatGPT 기술 총괄 | B71-P00 — 기술 계약과 통합 | ChatGPT 논리 역할 |
| A02 | 고객 화면 | B71-P02 — 고객 화면/API 연동 | ChatGPT 논리 역할 |
| A03 | 점주 화면 | B71-P03 — 점주 화면/API 연동 | ChatGPT 논리 역할 |
| A04 | 시스템 관리자 | B71-P04 — 관리자 화면/관리 API | ChatGPT 논리 역할 |
| A05 | 백엔드·DB | B71-P01, B71-EV22-20261217, B71-APP-SPLIT-MAIN — 권한·DB 접근 분리·앱 모듈 분할 | ChatGPT 논리 역할 |
| A06 | AI 챗봇 | B71-P05, B71-AUTO-RESPONSE-20261218 — 상담 통합·자동 대체 응답 | ChatGPT 논리 역할 |
| A07 | 정보보호 | 인증·인가·매장 격리 검토 범위 | ChatGPT 논리 역할 |
| A08 | Railway 배포 | CI·배포·볼륨 및 운영 변경 통제 | ChatGPT 논리 역할 |
| A09 | Codex Cloud 독립 품질검증 | B71-V01~V05 — 독립 검증 계획; 실제 독립 실행은 별도 기록 확인 | 독립 실행 배정 현황 별도 확인 |
| A10 | 평가·기술문서 | 평가 자료·기술 문서·추적표 정리 | ChatGPT 논리 역할 |

**공식 평가 유의사항:** [미션 원문 4.7·6.3](docs/mission.md)은 팀원별 유의미한 커밋 10회 이상을 요구한다. 실제 GitHub 계정과 PR 기록은 확인했으나 하나의 계정에서 AI 보조로 작성한 기록을 모두 사람이 직접 작성한 실적으로 계산하지 않는다. 현재 1인 개발팀 적용 여부와 개인 기여 인정 방식은 평가기관 판단 사항이다. 공식 평가 통과로 단정하지 않는다.

<a id="naito-24"></a>
### 네이토 평가 #24 — PR 로그 및 병합 기록

병합 요청(Pull Request, PR)은 기능·문서 변경을 별도 작업 브랜치에서 검토한 뒤 승인된 기준 브랜치로 통합하는 절차다. 다음 기록은 2026-12-18 GitHub에서 PR의 병합 여부, 원본·대상 브랜치, 병합 일시 및 커밋 지문을 직접 조회한 결과다. 모두 생성 계정은 `MetaStudy999`로 확인되었다. 제품 브랜치에 병합한 것과 main에 병합한 것을 구분한다.

| PR 번호 | 변경 요약 | 작업 브랜치 → 대상 브랜치 | 병합 일시 (KST) | 병합 커밋 | 상태 |
|---|---|---|---|---|---|
| [#26](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/pull/26) | 초기 통합 제품·승인 화면 | `feat/b71-visual-refinement-20261213` → `mission/b7-1-dev-20261212-01` | 2026-12-13 14:08 | [`5593b6b`](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/commit/5593b6b7e19bcf8038d2bbf4a728dffe478d15d2) | 병합 완료 |
| [#43](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/pull/43) | DB 접근 분리·22문항 근거 | `fix/b71-evaluation-22-20261217` → `mission/b7-1-dev-20261212-01` | 2026-12-17 23:51 | [`aa79a4d`](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/commit/aa79a4d96ecebb57da371ce37c0e9f2fbc048abe) | 병합 완료 |
| [#45](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/pull/45) | AI 실패 대체 응답·출처 표시 | `feat/b71-ai-auto-response-20261218` → `mission/b7-1-dev-20261212-01` | 2026-12-18 09:37 | [`a8c29df`](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/commit/a8c29dfa702a566dfc0039d670d653b4fd975807) | 병합 완료 |
| [#48](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/pull/48) | 제품 브랜치와 기존 main 문서 통합 | `integration/b71-main-20261218` → `main` | 2026-12-18 10:29 | [`4edc6fa`](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/commit/4edc6fa914422dbecd2f522f87c87246893fb098) | 병합 완료 |
| [#56](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/pull/56) | 22문항별 근거 보고서 | `docs/b71-evaluation-report-20261218` → `main` | 2026-12-18 13:11 | [`aacaedb`](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/commit/aacaedb5208e59520e91b3b7267f46a28c51bb9f) | 병합 완료 |
| [#57](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/pull/57) | 번호·서술·도식·근거 표 | `docs/b71-readable-evaluation-layout-20261218` → `main` | 2026-12-18 13:21 | [`f709c71`](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/commit/f709c71c116b62ff433cd3de404eb01074a282c8) | 병합 완료 |
| [#58](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/pull/58) | app.py를 8개 역할별 모듈로 분할 | `refactor/b71-app-split-main-20261218` → `main` | 2026-12-18 13:39 | [`bf5b788`](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/commit/bf5b788025328162f5ae02b5fc82a1fd727fee26) | 병합 완료 |
| [#59](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/pull/59) | 평가용 README와 15장 학습 안내 분리 | `docs/b71-evaluation-first-readme-20261218` → `main` | 2026-12-18 13:48 | [`3a5747b`](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/commit/3a5747b5f62eeeeea59bd964c102cfac3435d137) | 병합 완료 |

```mermaid
flowchart LR
    A["기능 작업 브랜치"] --> B["제품 브랜치: #26·#43·#45"]
    B -->|"통합 #48"| C["main"]
    D["평가·문서 브랜치: #56·#57·#59"] --> C
    E["리팩터링 브랜치: #58"] --> C
```

**평가자 확인 방법:** PR 링크 → 병합 표시 → 변경 파일(Files changed) → 커밋(Commits) → 병합 커밋 링크 순으로 대조한다. [전체 병합 PR 목록](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/pulls?q=is%3Apr+is%3Amerged) · [main 커밋 이력](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/commits/main/). 이 표는 주요 병합 8건의 예시이며 전체 PR 전수 목록이 아니다. PR 병합은 Railway 배포 완료를 의미하지 않는다.

<a id="naito-31"></a>
### 네이토 평가 #31 — 문서 버전과 Git 이력 대응표

문서는 단순 설명이 아니라 특정 Git 버전(커밋 SHA)과 연결하여 근거를 추적할 수 있어야 한다. 아래 표의 문서 링크는 변경될 수 있는 main 대신 **해당 PR의 실제 병합 커밋에 고정**되어 있다. GitHub에서 PR의 변경 파일 목록 및 병합 정보를 대조했고, 해당 문서의 내용과 기록된 변경을 연결하였다.

| 문서 버전 (병합 커밋) | 관련 PR | 문서에 기록된 내용 | 동일 PR에 포함된 관련 파일·근거 |
|---|---|---|---|
| [고객 화면 구현 문서](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/5593b6b7e19bcf8038d2bbf4a728dffe478d15d2/docs/customer-screen-implementation.md) (`5593b6b`) | [#26](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/pull/26) | 화면·API 연동 및 승인된 고객 UI 기록 | `tests/test_browser.py`, `tests/test_release_audit_browser.py` |
| [22문항 대응 문서](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/aa79a4d96ecebb57da371ce37c0e9f2fbc048abe/docs/evaluation/b71-22-item-readiness-20261217.md) (`aa79a4d`) | [#43](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/pull/43) | DB 접근 경계 개선과 이전/후속 검증의 구분 | `src/backend/chatbot/repositories.py`, `tests/test_evaluation_repository_boundaries.py` |
| [자동 응답 작업 기록](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/a8c29dfa702a566dfc0039d670d653b4fd975807/harness/records/B71-AUTO-RESPONSE-20261218.md) (`a8c29df`) | [#45](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/pull/45) | 선택 설정을 적용한 대체 응답·유형 표시; 기록 시점 후보 상태와 최종 PR 병합 상태 구분 | `src/backend/chatbot/provider.py`, `tests/test_ai_fallback.py` |
| [요구사항·평가 추적표](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/4edc6fa914422dbecd2f522f87c87246893fb098/docs/evaluation/traceability.md) (`4edc6fa`) | [#48](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/pull/48) | 제품과 기존 평가 문서 통합; T02 실제 팀 근거는 미확인으로 보존 | `README.md`, `docs/evaluation/evidence.md` |
| [22문항 근거 보고서 원본](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/aacaedb5208e59520e91b3b7267f46a28c51bb9f/README.md) (`aacaedb`) | [#56](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/pull/56) | 사용자 제공 22문항별 근거를 README에 수록 | `README.md`만 수정 |
| [번호형 상세 평가 보고서](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/f709c71c116b62ff433cd3de404eb01074a282c8/README.md) (`f709c71`) | [#57](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/pull/57) | 1.1~3.7, 문항별 설명·도식·근거 표 | `README.md`만 수정 |
| [앱 분할 기록](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/bf5b788025328162f5ae02b5fc82a1fd727fee26/harness/records/B71-APP-SPLIT-MAIN-20261218.md) (`bf5b788`) | [#58](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/pull/58) | 542줄→53줄, 분할 모듈 및 검증 근거 | `src/backend/chatbot/app.py`, `src/backend/chatbot/chat_routes.py`, `tests/test_evaluation_repository_boundaries.py` |
| [15장 학습자용 안내](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/3a5747b5f62eeeeea59bd964c102cfac3435d137/docs/README.md) (`3a5747b`) | [#59](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/pull/59) | 15장·59개 세부 항목 이동, 메인 평가 보고서 분리 | `README.md`, `docs/README.md`만 수정 |

**대조 방법:** 표의 문서 버전 링크에서 설명을 읽고, PR의 변경 파일과 커밋 목록에서 동일 경로의 추가·수정을 확인한다. 예를 들어 #58의 분할 기록에서 542줄→53줄을 확인한 뒤 [병합된 app.py](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/bf5b788025328162f5ae02b5fc82a1fd727fee26/src/backend/chatbot/app.py) 및 [실제 자동 시험 결과](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/actions/runs/50225403717)를 확인한다. #59의 문서는 15장 교안 이관만을 기록하며 #58 제품 변경을 다시 수행한 것으로 해석하지 않는다.

**현재 문서 기준:** 이번 보완 전 main 기준은 [`3a5747b`](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/commit/3a5747b5f62eeeeea59bd964c102cfac3435d137)이다. 이번 README에 추가하는 다섯 지적 사항의 실제 변경은 [README 파일 변경 이력](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/commits/main/README.md)에서 확인할 수 있다. 문서와 Git의 대응 근거를 추가했지만 과거 모든 커밋 작성자의 실제 작업자 신원까지 검증한 것은 아니다.


| 항목 | 근거 또는 확인 방법 |
|---|---|
| 협업·변경 이력 | [GitHub 커밋](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/commits/main/) · [초기 제품 PR #26](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/pull/26) · [DB 분리 PR #43](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/pull/43) · [자동 응답 PR #45](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/pull/45) · [분할 PR #58](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/pull/58) |
| 팀·검증 체계 | [AI 전문팀 및 통합 하네스](harness/README.md) · [10단계 진행 현황](docs/progress.md) — AI 논리적 역할과 실제 사람 기여를 구분 |
| 오류 확인 | 요청 ID로 운영 로그를 확인하고 API 429/타임아웃, 네트워크, DB, 인증·쿠키, 중복 요청을 [서비스 기술 문서](docs/service.md) 및 시험과 구분 |
| 한계 및 확장 | 캐시, 다국어, 접근성, 스케일 아웃, 기타 AI 제공자, AI 답변 품질 측정은 실제 구현과 추가 검토 대안을 구분 |
| 발표 및 포트폴리오 | [평가·슬라이드·발표 통합 안내](docs/presentation/README.md) — 실제 개인 기여, 화면·성능·오류 증거. 최종 PPTX/PDF·학습자 리허설·공식 평가는 별도 확인 |
| 이전 이력 | [12월 17일 이전 main](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/bef6733a3b5cbe5ca0f01a10d8bbd69b482949dd/README.md) · [백업](backup/) · [이전 목차 원본](backup/README.md) |

## 7. 학습 및 개발 자료

<a name="13-장별-따라하기"></a>
**[장별 따라하기 (15장·59개 하위 항목)](docs/README.md)** — 모든 장별 교안·실습 및 개발환경·실행·시험 명령을 학습자용 문서로 이관했다.

<a name="12-빠른-시작"></a>
- [빠른 시작 및 실습 방법](docs/README.md#빠른-시작)
- [통합 설계·개발 방법론](docs/engineering-design-standard.md) · [단계별 개선 계획](docs/engineering-improvement-plan.md) · [개선 실행 기록](docs/engineering-improvement-execution.md)
- [업무 지식 지도](docs/knowledge/README.md) · [API·코드·시험 연결](docs/knowledge/traceability.yaml)
- [미션 맞춤형 운영 전략](docs/mission-profile.md) · [공통 README 양식](README_TEMPLATE.md) · [공통 운영 지침](AGENTS.md)
- [시험 코드](tests/) · [확정 디자인 자료](docs/design/README.md)

<a name="19-발표-및-포트폴리오"></a>
[발표·포트폴리오 자료](docs/presentation/README.md) · [메인 평가 보고서](#ocr-평가-체크리스트-22문항)
