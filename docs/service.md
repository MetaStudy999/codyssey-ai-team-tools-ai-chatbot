# B7-1 챗봇 실행과 운영

학습자가 웹에서 질문을 이어 가고 자기 대화를 다시 읽을 수 있는 서비스다. 운영자는 요청 ID로 AI 응답과 저장 실패를 추적한다. 실행 및 시험 명령은 [README 빠른 시작](../README.md#12-빠른-시작)과 [진행 기록](progress.md#mission-dev-20261212-01)에 있다.

## 요청 흐름

```mermaid
flowchart LR
    UI["브라우저 · 계정과 대화 화면"]
    API["FastAPI · 입력 검증과 요청 기록"]
    AUTH["Auth · 사용자 확인"]
    DB[("SQLite · 계정, 세션, 대화")]
    AI["AI 어댑터 · 비동기 HTTP"]
    UP["설정된 AI 제공자 또는 로컬 모의 전송"]
    UI -->|"Bearer 토큰과 질문"| API
    API --> AUTH --> DB
    API -->|"같은 사용자의 최근 대화 읽기 · 답변 저장"| DB
    API -->|"문맥과 현재 질문"| AI --> UP
    UP --> AI --> API -->|"저장된 답변 또는 오류"| UI
```

`src/backend/chatbot/app.py`가 HTTP 요청과 이벤트를 처리한다. `src/backend/chatbot/auth.py`가 비밀번호와 세션을 확인하고 `src/backend/chatbot/store.py`가 SQL을 실행한다. `src/backend/chatbot/provider.py`는 최근 최대 3개의 완전한 질문·응답 쌍을 합계 6,000자 안에서 시간순으로 구성한다. 문맥은 사용자별로 제한되며 현재 질문은 별도로 전달된다. 제공자 형식이 다르면 어댑터를 수정해야 한다.

## HTTP 요청과 응답

JSON 요청에는 `Content-Type: application/json`을 사용한다. 보호된 경로에는 로그인 응답의 토큰을 `Authorization: Bearer <access_token>`으로 전달한다.

| 요청 | 예시 본문 | 성공 응답 |
|---|---|---|
| `POST /api/auth/register` | `{"name":"demo","password":"example-password"}` | 201 · `{"user_id":1}` |
| `POST /api/auth/login` | `{"name":"demo","password":"example-password"}` | 200 · `{"access_token":"<token>","token_type":"bearer"}` |
| `POST /api/chat` | `{"question":"직전에 무엇을 물어봤지?","submission_id":"123e4567-e89b-42d3-a456-426614174000"}` | 200 · `answer`, `chat_id`, `chat`, `request_id` |
| `GET /api/me/chats` | — | 200 · 로그인 사용자의 `id`, `created_at`, `question`, `answer` 배열 |
| `POST /api/auth/logout` | — | 204 · 현재 토큰 폐기 |
| `GET /healthz`, `GET /readyz` | — | 200 · 프로세스 응답 상태, SQLite 읽기 가능 여부 |

오류에는 `detail`과 `request_id`가 있다. 401은 인증 오류, 409는 등록 충돌·진행 중인 질문·제출 ID 충돌, 422는 입력 오류다. AI 장애는 `AI_RATE_LIMIT`(429), `AI_UNAVAILABLE`(502), `AI_TIMEOUT`(504), DB 장애는 `DB_UNAVAILABLE`(503)로 안내한다. 제공자의 429 응답에 유효한 `Retry-After`가 있으면 초 단위로 전달한다. 날짜 형식은 현재 UTC 시각과의 차이를 초로 환산한다. AI 요청은 최대 한 번 호출하며, 실패 응답은 대화에 추가하지 않는다. [RFC 9110 §10.2.3](https://www.rfc-editor.org/rfc/rfc9110.html#section-10.2.3)

`submission_id`는 선택 사항이다. 동일 사용자의 같은 ID와 같은 질문은 이미 저장된 답변을 재사용한다. 같은 ID에 다른 질문을 보내면 409를 반환한다. 웹 화면은 응답 유실 시 같은 질문을 다시 보내면 원래 ID를 사용한다. 제공자가 응답한 뒤 저장 전에 실패한 경우에는 다시 보내면 제공자를 다시 호출할 수 있다. 진행 중인 질문은 사용자마다 한 건으로 제한하며 이 제한은 단일 서버 프로세스에 적용된다.

## SQLite에 저장되는 데이터

현재 제품의 스키마 정의는 18개 테이블이다. 업무별 책임과 모든 필드, 기본키(PK), 외래키(FK), 인덱스는 [데이터 사전 및 ERD](knowledge/database.md)에서 확인한다.

| 업무 | 실제 테이블 |
|---|---|
| 인증·세션 | `users`, `credentials`, `sessions`, `browser_sessions` |
| 회원·승인·감사 | `member_accounts`, `member_requests`, `member_audit`, `member_settings`, `admin_owner` |
| AI 이용 승인·한도 | `ai_access`, `ai_admin_limit`, `live_call_reservations` |
| 상담·중복 방지 | `chats`, `chat_submissions`, `store_chat_context` |
| 매장·주문·예약 | `stores`, `store_catalogs`, `store_requests` |

인증 후 사용자 본인의 대화만 조회하며, 매장 상담은 공유 동의와 매장 범위 검증을 적용한다. API의 Bearer 토큰과 브라우저 쿠키 기반 로그인 유지 계약은 독립적이다. 브라우저 세션에는 활동 만료 및 절대 만료, 상태 변경 요청의 CSRF 보호와 로그아웃 폐기가 적용된다. 자세한 조건은 [세션·탐색 문서](session-navigation.md)와 [회원 승인 문서](membership-roles.md)를 참조한다.

서버 로그는 Uvicorn 로그 출력으로 JSON 이벤트를 남긴다. 요청 ID로 `request_received`, `ai_call_start`, `ai_call_success` 또는 `ai_call_failure`, `db_save_success` 또는 `db_save_failure`, `request_finished`를 연결한다. 이 이벤트에는 질문, 답변, 비밀번호, 토큰, API 키가 들어가지 않는다. 로그와 DB는 UTC로 기록하며 브라우저에 표시하는 시각은 기기 시간대를 따른다.

## 환경 설정

환경 변수 값이 `.env`보다 우선한다. 기본 `mock` 모드는 외부 AI를 호출하지 않고 고정된 형식의 응답을 반환한다. 실사용 승인을 받은 환경은 제공자 설정을 서버에만 둔다.

| 설정 | 기본값 및 의미 |
|---|---|
| `CHAT_DB_PATH` | `data/chatbot.sqlite3`. SQLite 파일을 보관할 쓰기 가능한 경로 |
| `CHAT_SESSION_SECONDS` | `900`. 로그인 토큰 만료 시간(초) |
| `AI_MODE` | `mock`. 승인받은 제공자를 연결할 때 `live` |
| `AI_API_URL` | `live`에서 사용하는 전체 HTTPS 엔드포인트. 요청은 `model`, `messages`를 보내고 `choices[0].message.content`를 읽는다. |
| `AI_MODEL` | `live` 모드에서 제공자가 사용할 모델 |
| `AI_API_KEY` | `live` 모드에서 서버가 사용하는 인증 키 |
| `AI_TIMEOUT_SECONDS` | `10`. AI 응답의 전체 대기 시간(초), 최댓값 30 |

### Railway 스테이징 실제 AI 연동 (2026-12-15 설정 기준)

대상은 `codyssey-ai-chatbot` 프로젝트의 `staging` 환경, `b7-1-chatbot` 서비스다. 기존 개발·자동 회귀시험의 기본 `AI_MODE=mock`은 유지하고, 사용자가 승인한 실제 AI 연동 설정은 Railway 서비스 변수에만 지정한다. 아래 값은 `src/backend/chatbot/settings.py`의 현재 제한에 맞춘다. 실제 배포 승인 및 호출 결과는 별도로 확인한다.

```dotenv
AI_MODE=live
AI_LIVE_APPROVED=YES
AI_LIVE_MAX_CALLS=100
AI_API_URL=https://api.openai.com/v1/chat/completions
AI_MODEL=gpt-6-luna
AI_TIMEOUT_SECONDS=10
CHAT_ADMIN_MANAGED=YES
```

- `AI_API_KEY`는 Railway에 이미 저장한 유효한 키를 유지한다. 실제 키는 이 문서, `.env.example`, GitHub, 로그에 저장하지 않는다.
- 관리자 관리 모드에서는 기존 관리자·사용자별 AI 사용 승인을 유지한다. 이 모드가 아닌 경우에는 `AI_LIVE_USER_IDS`에 확인된 숫자 계정 ID가 필요하다.
- `AI_LIVE_MAX_CALLS=100`은 DB에 누적되는 전체 호출 예약 한도이며 하루 한도나 금액 한도가 아니다. 이미 사용한 횟수와 관리자 설정 한도에 따라 남은 호출 가능 횟수가 달라진다.
- 현재 코드에서 실제 호출은 위 HTTPS 주소 및 모델 이름만 허용한다. API 키의 유효성, 모델 사용 권한, 실제 응답과 비용은 별도 승인 후 확인한다.
- Railway 대시보드에서 Variables를 설정하고 대기 변경을 검토한 후 승인된 수동 배포로 반영한다. 자동 배포 차단, 기존 영구 볼륨, 인증 및 데이터 격리는 유지한다. 배포 후 `/readyz`와 승인 계정의 실제 응답을 구분해 확인한다.
- 문제가 있거나 비용을 중단해야 하면 `AI_MODE=mock`으로 되돌려 승인된 수동 배포를 수행한다. DB 삭제나 초기화는 하지 않는다; 누적 호출 기록도 보존한다.

승인된 배포 환경에서는 같은 Uvicorn 진입점을 단일 워커로 실행하고 HTTPS 역방향 프록시 뒤에 연결한다. SQLite 위치는 서비스 재시작 후에도 유지되는 저장소로 지정한다. `/readyz`는 DB 읽기를 검사하며 외부 제공자 호출이나 DB 쓰기 검사를 수행하지 않는다. 배포 환경에서는 외부 네트워크 접속, HTTPS, 저장 지속성, 실제 AI 응답을 별도로 확인해야 한다. 실제 팀 역할, 개인별 기여 및 PR 병합은 [진행 기록](progress.md#mission-dev-20261212-01)을 참조한다.
