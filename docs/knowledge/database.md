# B7-1 데이터 사전 및 개체 관계도(ERD)

2026-12-16 · 제품 기준 c6ea5984의 SQL 정의를 합성 SQLite 메모리 DB로 실행해 생성한 구조 기록. 운영 DB를 읽지 않았다. 보존 종료/삭제 기간은 미확정이므로 임의 삭제하지 않는다. 권한 열은 서비스 애플리케이션 책임이며 DB 자체의 역할 권한을 뜻하지 않는다.

> 2026-12-16 보완 후보: [8개 읽기 전용 명칭 및 대응 관계](database-naming.md). 아래 18개는 물리 원본 테이블이며 뷰는 별도 FK를 가지지 않는다.

## 개념 모델

계정 → 인증·회원·승인 → 매장/상담 → 예약·주문 → 감사 및 AI 시도 한도. 인증 정보와 업무 상태, 성공 저장과 외부 호출 시도, 현재 상태와 이력을 구분한다.

## 논리 모델 및 물리 관계

아래 관계는 SQL 외래키(FK)에서 도출했다. 복합 기본키 및 선택 관계의 세부 조건은 필드 표를 참조한다.

```mermaid
erDiagram
    users ||--o| credentials : "user_id"
    users ||--o{ sessions : "user_id"
    sessions ||--o| browser_sessions : "token_hash"
    users ||--o{ chats : "user_id"
    users ||--o| admin_owner : "user_id"
    users ||--o| ai_access : "user_id"
    users ||--o{ live_call_reservations : "user_id"
    users ||--o| stores : "owner_user_id"
    stores ||--o| store_catalogs : "store_id"
    stores ||--o{ store_chat_context : "store_id"
    chats ||--o| store_chat_context : "chat_id"
    users ||--o{ store_requests : "user_id"
    stores ||--o{ store_requests : "store_id"
    chats ||--o{ chat_submissions : "chat_id"
    users ||--o{ chat_submissions : "user_id"
    stores o|--o{ member_accounts : "store_id"
    users ||--o| member_accounts : "user_id"
    users o|--o{ member_requests : "decided_by"
    stores o|--o{ member_requests : "store_id"
    users ||--o{ member_requests : "user_id"
    users ||--o{ member_audit : "target_id"
    users ||--o{ member_audit : "actor_id"
    ai_admin_limit {
        INTEGER singleton PK
        INTEGER cap
    }
    member_settings {
        TEXT key PK
        TEXT value
    }
```

## 업무별 책임과 정규화 결정

| 테이블 | 책임 | 수명 | 접근 | 정규화/통합 결정 |
|---|---|---|---|---|
| `users` | 계정 식별과 이름 | 계정 생성부터 삭제 정책 확정까지 | 인증/관리; 타 사용자 원문 제한 | 유지: 인증 정보와 분리 |
| `credentials` | 비밀번호 검증 정보 | 계정·비밀번호 변경 수명 | 인증 서버만; 외부 응답 금지 | 유지: 민감정보 격리 |
| `sessions` | API 토큰 해시와 만료 | 발급~만료/폐기 | 인증 서버만 | 유지: 독립 Bearer 계약 |
| `browser_sessions` | 브라우저 활동 및 절대 만료 | 부모 세션과 연동 | 세션 서버만 | 유지: 브라우저별 추가 속성, API 세션과 구분 |
| `chats` | 사용자 질문·AI 답변 | 대화 생성~보존 정책 | 본인, 명시 공유 범위 | 유지: 핵심 대화 |
| `admin_owner` | 기존 보호 관리자 식별 | 보호 초기 설정 수명 | 관리 서버만 | 유지: 신규 역할과 레거시 계약 구별 |
| `ai_access` | 계정별 AI 사용 승인 | 승인/회수 시 갱신 | 인증된 관리자/서버 | 유지: 가입 승인과 별도 |
| `ai_admin_limit` | 전체 누적 AI 호출 상한 | 관리자 정책 변경 | 관리자/서버 | 유지: 단일 행 정책 |
| `live_call_reservations` | 실제 AI 시도 예약과 누적 한도 | 시도 전 기록; 실패도 보존 | 관리자 집계/서버 | 유지: 채팅 성공과 다른 수명 |
| `stores` | 점주 소유 매장 | 매장 생성~보존 정책 | 공개 필드/점주 관리 | 유지: 독립 업무 개체 |
| `store_catalogs` | 매장별 상품/서비스 설명과 개정 | 카탈로그 개정 시 갱신 | 공개 필드/점주 수정 | 유지: 선택적 1:1, 문서 개정 |
| `store_chat_context` | 공유 대화의 매장 연결 | 대화 저장과 함께 생성 | 본인·허용 매장 점주 | 유지: 공유하지 않은 대화와 구분 |
| `store_requests` | 예약·주문 접수와 상태, 당시 정보 | 접수~종료 및 보존 | 본인/해당 점주 | 유지: kind로 공통 업무 통합, 스냅샷 보존 |
| `chat_submissions` | 사용자별 제출 ID와 저장 대화 매핑 | 성공한 제출과 함께 생성 | 상담 서버만 | 유지: 선택적 멱등성 계약 |
| `member_settings` | 회원 기능 활성화 등 설정 | 설정 변경 시 갱신 | 서버 설정 | 유지: 레거시 호환 |
| `member_accounts` | 회원 역할·승인·매장·표시명 | 가입/승인/역할 변경 | 본인/범위 내 관리자 | 유지: users와 1:1이나 독립 업무 책임 |
| `member_requests` | 회원 가입·역할 변경 신청 | 대기~결정 기록 | 본인/해당 승인자 | 유지: 여러 이력과 현재 상태 분리 |
| `member_audit` | 회원 변경 전후·사유·행위자 | 변경 시 추가; 보존 정책 | 인가된 관리자/감사 | 유지: 감사 이력과 현재 상태 분리 |

**결정 ADR-KP04:** 현행 물리 18개 유지. 1:1 통합은 민감정보·독립 수명·기존 계약의 복잡도를 증가시킬 수 있으므로 실측 근거가 생길 때만 검토한다. 단순 테이블 수가 성능을 보장하지 않는다. JSON은 카탈로그·신청 스냅샷·감사 기록의 의도적인 모델이며 검색 필요성이 증가할 때 분해를 검토한다.

## 물리 데이터 사전

PK=기본키, FK=외래키. 필수 표시는 SQL NOT NULL 또는 PK(일부 SQLite TEXT PK는 명시 NOT NULL과 동일하지 않을 수 있음); 기본값 없음은 —. 정확한 CHECK/UNIQUE 제약은 각 테이블 DDL에 표시한다.

### `users`

| 필드 | 유형 | 필수/키 | 기본값 | 의미 |
|---|---|---|---|---|
| `id` | INTEGER | NULL 허용(DDL), PK 1 | — | 행 식별자 |
| `name` | TEXT | NOT NULL | — | 로그인 이름 또는 매장 이름 |

```sql
CREATE TABLE users (
    id INTEGER PRIMARY KEY, name TEXT UNIQUE NOT NULL
);
```

### `credentials`

| 필드 | 유형 | 필수/키 | 기본값 | 의미 |
|---|---|---|---|---|
| `user_id` | INTEGER | NULL 허용(DDL), PK 1, FK → users.id | — | 대상 사용자 식별자 |
| `salt` | BLOB | NOT NULL | — | 비밀번호 해시 솔트 |
| `digest` | BLOB | NOT NULL | — | 비밀번호 검증 해시 |
| `rounds` | INTEGER | NOT NULL | — | 비밀번호 해시 반복 횟수 |

```sql
CREATE TABLE credentials (
    user_id INTEGER PRIMARY KEY REFERENCES users(id),
    salt BLOB NOT NULL, digest BLOB NOT NULL, rounds INTEGER NOT NULL
);
```

### `sessions`

| 필드 | 유형 | 필수/키 | 기본값 | 의미 |
|---|---|---|---|---|
| `token_hash` | TEXT | NULL 허용(DDL), PK 1 | — | 토큰 SHA-256 검증 해시 |
| `user_id` | INTEGER | NOT NULL, FK → users.id | — | 대상 사용자 식별자 |
| `expires_at` | REAL | NOT NULL | — | 세션 만료 시각(Unix 초) |

```sql
CREATE TABLE sessions (
    token_hash TEXT PRIMARY KEY,
    user_id INTEGER NOT NULL REFERENCES users(id),
    expires_at REAL NOT NULL
);
```

인덱스:
```sql
CREATE INDEX sessions_expiry ON sessions(expires_at)
```

### `browser_sessions`

| 필드 | 유형 | 필수/키 | 기본값 | 의미 |
|---|---|---|---|---|
| `token_hash` | TEXT | NULL 허용(DDL), PK 1, FK → sessions.token_hash | — | 토큰 SHA-256 검증 해시 |
| `created_at` | REAL | NOT NULL | — | 생성 시각(REAL은 Unix 초, TEXT는 UTC ISO) |
| `absolute_expires_at` | REAL | NOT NULL | — | 브라우저 세션 절대 만료 시각 |
| `last_activity_at` | REAL | NOT NULL | — | 최근 활동 시각 |

```sql
CREATE TABLE browser_sessions (
    token_hash TEXT PRIMARY KEY REFERENCES sessions(token_hash) ON DELETE CASCADE,
    created_at REAL NOT NULL, absolute_expires_at REAL NOT NULL,
    last_activity_at REAL NOT NULL
);
```

### `chats`

| 필드 | 유형 | 필수/키 | 기본값 | 의미 |
|---|---|---|---|---|
| `id` | INTEGER | NULL 허용(DDL), PK 1 | — | 행 식별자 |
| `user_id` | INTEGER | NOT NULL, FK → users.id | — | 대상 사용자 식별자 |
| `created_at` | TEXT | NOT NULL | — | 생성 시각(REAL은 Unix 초, TEXT는 UTC ISO) |
| `question` | TEXT | NOT NULL | — | 사용자 질문 |
| `answer` | TEXT | NOT NULL | — | AI 답변 |

```sql
CREATE TABLE chats (
    id INTEGER PRIMARY KEY,
    user_id INTEGER NOT NULL REFERENCES users(id),
    created_at TEXT NOT NULL,
    question TEXT NOT NULL, answer TEXT NOT NULL
);
```

인덱스:
```sql
CREATE INDEX chats_user_time ON chats(user_id, created_at, id)
```

### `admin_owner`

| 필드 | 유형 | 필수/키 | 기본값 | 의미 |
|---|---|---|---|---|
| `singleton` | INTEGER | NULL 허용(DDL), PK 1 | — | 단일 정책 행 식별자(1) |
| `user_id` | INTEGER | NOT NULL, FK → users.id | — | 대상 사용자 식별자 |

```sql
CREATE TABLE admin_owner (
    singleton INTEGER PRIMARY KEY CHECK(singleton=1),
    user_id INTEGER NOT NULL REFERENCES users(id)
);
```

### `ai_access`

| 필드 | 유형 | 필수/키 | 기본값 | 의미 |
|---|---|---|---|---|
| `user_id` | INTEGER | NULL 허용(DDL), PK 1, FK → users.id | — | 대상 사용자 식별자 |
| `allowed` | INTEGER | NOT NULL | — | AI 이용 허용(0/1) |

```sql
CREATE TABLE ai_access (
    user_id INTEGER PRIMARY KEY REFERENCES users(id),
    allowed INTEGER NOT NULL CHECK(allowed IN (0,1))
);
```

### `ai_admin_limit`

| 필드 | 유형 | 필수/키 | 기본값 | 의미 |
|---|---|---|---|---|
| `singleton` | INTEGER | NULL 허용(DDL), PK 1 | — | 단일 정책 행 식별자(1) |
| `cap` | INTEGER | NOT NULL | — | 전체 누적 시도 상한 |

```sql
CREATE TABLE ai_admin_limit (
    singleton INTEGER PRIMARY KEY CHECK(singleton=1),
    cap INTEGER NOT NULL CHECK(cap BETWEEN 0 AND 100)
);
```

### `live_call_reservations`

| 필드 | 유형 | 필수/키 | 기본값 | 의미 |
|---|---|---|---|---|
| `id` | INTEGER | NULL 허용(DDL), PK 1 | — | 행 식별자 |
| `user_id` | INTEGER | NOT NULL, FK → users.id | — | 대상 사용자 식별자 |
| `created_at` | TEXT | NOT NULL | — | 생성 시각(REAL은 Unix 초, TEXT는 UTC ISO) |

```sql
CREATE TABLE live_call_reservations (
    id INTEGER PRIMARY KEY,
    user_id INTEGER NOT NULL REFERENCES users(id),
    created_at TEXT NOT NULL
);
```

### `stores`

| 필드 | 유형 | 필수/키 | 기본값 | 의미 |
|---|---|---|---|---|
| `id` | INTEGER | NULL 허용(DDL), PK 1 | — | 행 식별자 |
| `owner_user_id` | INTEGER | NOT NULL, FK → users.id | — | 소유 점주 ID |
| `name` | TEXT | NOT NULL | — | 로그인 이름 또는 매장 이름 |
| `description` | TEXT | NOT NULL | `''` | 설명 |

```sql
CREATE TABLE stores (
    id INTEGER PRIMARY KEY,
    owner_user_id INTEGER NOT NULL UNIQUE REFERENCES users(id),
    name TEXT NOT NULL CHECK(length(trim(name)) BETWEEN 1 AND 100),
    description TEXT NOT NULL DEFAULT '' CHECK(length(description) <= 1000)
);
```

### `store_catalogs`

| 필드 | 유형 | 필수/키 | 기본값 | 의미 |
|---|---|---|---|---|
| `store_id` | INTEGER | NULL 허용(DDL), PK 1, FK → stores.id | — | 관련 매장 ID |
| `revision` | INTEGER | NOT NULL | — | 낙관적 동시성 개정 번호 |
| `content` | TEXT | NOT NULL | — | 카탈로그 JSON 내용 |

```sql
CREATE TABLE store_catalogs (
    store_id INTEGER PRIMARY KEY REFERENCES stores(id),
    revision INTEGER NOT NULL CHECK(revision>0),
    content TEXT NOT NULL
);
```

### `store_chat_context`

| 필드 | 유형 | 필수/키 | 기본값 | 의미 |
|---|---|---|---|---|
| `chat_id` | INTEGER | NULL 허용(DDL), PK 1, FK → chats.id | — | 저장 대화 ID |
| `store_id` | INTEGER | NOT NULL, FK → stores.id | — | 관련 매장 ID |

```sql
CREATE TABLE store_chat_context (
    chat_id INTEGER PRIMARY KEY REFERENCES chats(id),
    store_id INTEGER NOT NULL REFERENCES stores(id)
);
```

인덱스:
```sql
CREATE INDEX store_chat_scope ON store_chat_context(store_id,chat_id)
```

### `store_requests`

| 필드 | 유형 | 필수/키 | 기본값 | 의미 |
|---|---|---|---|---|
| `id` | INTEGER | NULL 허용(DDL), PK 1 | — | 행 식별자 |
| `store_id` | INTEGER | NOT NULL, FK → stores.id | — | 관련 매장 ID |
| `user_id` | INTEGER | NOT NULL, FK → users.id | — | 대상 사용자 식별자 |
| `request_key` | TEXT | NOT NULL | — | 사용자별 주문·예약 요청 키 |
| `kind` | TEXT | NOT NULL | — | 예약/주문 유형 |
| `state` | TEXT | NOT NULL | — | 업무 처리 상태 |
| `payload` | TEXT | NOT NULL | — | 요청 내용 JSON |
| `snapshot` | TEXT | NOT NULL | — | 접수 당시 가격·수량 등 JSON |
| `created_at` | TEXT | NOT NULL | — | 생성 시각(REAL은 Unix 초, TEXT는 UTC ISO) |
| `updated_at` | TEXT | NOT NULL | — | 마지막 변경 시각 UTC |

```sql
CREATE TABLE store_requests (
    id INTEGER PRIMARY KEY,
    store_id INTEGER NOT NULL REFERENCES stores(id),
    user_id INTEGER NOT NULL REFERENCES users(id),
    request_key TEXT NOT NULL,
    kind TEXT NOT NULL CHECK(kind IN ('reservation','order')),
    state TEXT NOT NULL CHECK(state IN ('pending','accepted','rejected','completed','cancelled')),
    payload TEXT NOT NULL,
    snapshot TEXT NOT NULL,
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL,
    UNIQUE(user_id,request_key)
);
```

인덱스:
```sql
CREATE INDEX store_requests_shop ON store_requests(store_id,id)
CREATE INDEX store_requests_user ON store_requests(user_id,id)
```

### `chat_submissions`

| 필드 | 유형 | 필수/키 | 기본값 | 의미 |
|---|---|---|---|---|
| `user_id` | INTEGER | NOT NULL, PK 1, FK → users.id | — | 대상 사용자 식별자 |
| `submission_id` | TEXT | NOT NULL, PK 2 | — | 상담 제출 ID |
| `chat_id` | INTEGER | NOT NULL, FK → chats.id | — | 저장 대화 ID |

```sql
CREATE TABLE chat_submissions (
    user_id INTEGER NOT NULL REFERENCES users(id),
    submission_id TEXT NOT NULL,
    chat_id INTEGER NOT NULL REFERENCES chats(id),
    PRIMARY KEY (user_id, submission_id)
);
```

### `member_settings`

| 필드 | 유형 | 필수/키 | 기본값 | 의미 |
|---|---|---|---|---|
| `key` | TEXT | NULL 허용(DDL), PK 1 | — | 설정 이름 |
| `value` | TEXT | NOT NULL | — | 설정 값 |

```sql
CREATE TABLE member_settings (key TEXT PRIMARY KEY, value TEXT NOT NULL);
```

### `member_accounts`

| 필드 | 유형 | 필수/키 | 기본값 | 의미 |
|---|---|---|---|---|
| `user_id` | INTEGER | NULL 허용(DDL), PK 1, FK → users.id | — | 대상 사용자 식별자 |
| `role` | TEXT | NOT NULL | — | 현재 회원 역할 |
| `status` | TEXT | NOT NULL | — | 현재 회원 승인 상태 |
| `store_id` | INTEGER | NULL 허용(DDL), FK → stores.id | — | 관련 매장 ID |
| `display_name` | TEXT | NOT NULL | `''` | 화면 표시 이름 |
| `legacy` | INTEGER | NOT NULL | `0` | 레거시 회원 여부 |
| `revision` | INTEGER | NOT NULL | `1` | 낙관적 동시성 개정 번호 |

```sql
CREATE TABLE member_accounts (
    user_id INTEGER PRIMARY KEY REFERENCES users(id),
    role TEXT NOT NULL CHECK(role IN ('customer','store_owner','system_admin','super_admin')),
    status TEXT NOT NULL CHECK(status IN ('pending','approved','rejected','suspended')),
    store_id INTEGER REFERENCES stores(id), display_name TEXT NOT NULL DEFAULT '',
    legacy INTEGER NOT NULL DEFAULT 0 CHECK(legacy IN (0,1)),
    revision INTEGER NOT NULL DEFAULT 1
);
```

### `member_requests`

| 필드 | 유형 | 필수/키 | 기본값 | 의미 |
|---|---|---|---|---|
| `id` | INTEGER | NULL 허용(DDL), PK 1 | — | 행 식별자 |
| `user_id` | INTEGER | NOT NULL, FK → users.id | — | 대상 사용자 식별자 |
| `requested_role` | TEXT | NOT NULL | — | 신청 역할 |
| `store_id` | INTEGER | NULL 허용(DDL), FK → stores.id | — | 관련 매장 ID |
| `store_name` | TEXT | NOT NULL | `''` | 신청 당시 매장 이름 |
| `description` | TEXT | NOT NULL | `''` | 설명 |
| `reason` | TEXT | NOT NULL | `''` | 신청/변경 사유 |
| `state` | TEXT | NOT NULL | — | 업무 처리 상태 |
| `created_at` | TEXT | NOT NULL | — | 생성 시각(REAL은 Unix 초, TEXT는 UTC ISO) |
| `decided_at` | TEXT | NULL 허용(DDL) | — | 승인·거절 시각 UTC |
| `decided_by` | INTEGER | NULL 허용(DDL), FK → users.id | — | 처리 관리자 ID |
| `decision_reason` | TEXT | NOT NULL | `''` | 결정 사유 |

```sql
CREATE TABLE member_requests (
    id INTEGER PRIMARY KEY, user_id INTEGER NOT NULL REFERENCES users(id),
    requested_role TEXT NOT NULL CHECK(requested_role IN ('customer','store_owner','system_admin')),
    store_id INTEGER REFERENCES stores(id), store_name TEXT NOT NULL DEFAULT '',
    description TEXT NOT NULL DEFAULT '', reason TEXT NOT NULL DEFAULT '',
    state TEXT NOT NULL CHECK(state IN ('pending','approved','rejected')),
    created_at TEXT NOT NULL, decided_at TEXT, decided_by INTEGER REFERENCES users(id),
    decision_reason TEXT NOT NULL DEFAULT ''
);
```

인덱스:
```sql
CREATE UNIQUE INDEX member_one_pending ON member_requests(user_id) WHERE state='pending'
```

### `member_audit`

| 필드 | 유형 | 필수/키 | 기본값 | 의미 |
|---|---|---|---|---|
| `id` | INTEGER | NULL 허용(DDL), PK 1 | — | 행 식별자 |
| `actor_id` | INTEGER | NOT NULL, FK → users.id | — | 행위자 ID |
| `target_id` | INTEGER | NOT NULL, FK → users.id | — | 변경 대상 ID |
| `action` | TEXT | NOT NULL | — | 감사 작업 유형 |
| `previous` | TEXT | NOT NULL | — | 변경 전 JSON |
| `current` | TEXT | NOT NULL | — | 변경 후 JSON |
| `reason` | TEXT | NOT NULL | — | 신청/변경 사유 |
| `request_id` | TEXT | NOT NULL | — | 상관관계 요청 ID |
| `created_at` | TEXT | NOT NULL | — | 생성 시각(REAL은 Unix 초, TEXT는 UTC ISO) |

```sql
CREATE TABLE member_audit (
    id INTEGER PRIMARY KEY, actor_id INTEGER NOT NULL REFERENCES users(id),
    target_id INTEGER NOT NULL REFERENCES users(id), action TEXT NOT NULL,
    previous TEXT NOT NULL, current TEXT NOT NULL, reason TEXT NOT NULL,
    request_id TEXT NOT NULL, created_at TEXT NOT NULL
);
```

## 확장 및 운영 변경 기준

현재 단일 워커, 짧은 쓰기 트랜잭션과 현재 인덱스를 유지한다. 운영 지연·읽기/쓰기 비율·잠금 경쟁·DB 크기를 측정한 후 쿼리와 인덱스를 먼저 검토한다. SQLite의 동시 쓰기 한계에 도달하면 서버형 관계형 DB를 비교한다. 운영 복제·백업·복원·전환은 별도 승인 필요.
