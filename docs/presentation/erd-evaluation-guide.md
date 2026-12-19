# 미션 7-1 데이터베이스 ERD 평가 설명서

- 기준일: 2026-12-16 (한국시간). 제품 기준: [0b4b8f21](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/commit/0b4b8f21f913eaa47f78d937f65823e8d57fda25), 제품 브랜치 `mission/b7-1-dev-20261212-01`.
- 목적: 평가자가 업무 목적 → 데이터 관계 → 실제 함수 → 시험 결과를 한 흐름으로 이해하도록 설명한다. 기존 [25개 목차](erd-evaluation-outline.md), [공식 평가 원문](../evaluation/criteria.md), [15장 교안](../../README.md#13-장별-따라하기)은 그대로 유지한다.
- 읽는 법: 각 장의 **발표 핵심**을 먼저 읽고, ERD와 코드 링크를 열어 근거를 설명한다. 그림은 실제 SQL 정의를 기준으로 한 개체 관계도(Entity Relationship Diagram, ERD)이다. 데이터 값은 가상의 예시만 사용한다. PK=기본키, FK=외래키, UK=고유키, NN=NOT NULL(필수 입력). 선의 `||`은 정확히 하나, `o|`은 없거나 하나, `o{`은 없거나 여러 개를 뜻한다.
- ERD 테이블 제목은 **한글 업무 이름 (실제 영문 테이블명)** 형태로 표시한다. 표기용 별칭만 추가하며 SQL 테이블 이름이나 관계는 변경하지 않는다. [Mermaid 개체 이름 별칭 문법](https://mermaid.js.org/syntax/entityRelationshipDiagram.html#entity-name-aliases).
- ERD 필드 읽는 순서: 자료형 → 실제 필드명 → 키(PK/FK/UK) → **한글 이름 : 업무 설명**. 마지막 열은 설명용 주석이며 실제 DB에 열을 추가한 것이 아니다. 전체 ERD는 관계 요약, 07~12장은 모든 필드의 상세 설명이다. [Mermaid 필드 설명 문법](https://mermaid.js.org/syntax/entityRelationshipDiagram.html#attribute-keys-and-comments).
- 근거 수준: **현행 소스**(기준 커밋), **격리 시험**(시험용 DB·모의 AI), **운영 확인**(기존 배포 기록), **향후 제안**을 분리한다. §24가 검증 근거 원장이다. 코드 링크는 이 설명서와 동일한 제품 스냅샷의 경로와 줄 번호이다. 실제 운영 DB를 조회·수정하거나 신규 AI 호출을 실행하지 않았다.
- 발표 연계: [슬라이드 원고](slides.md) · [대본](script.md) · [발표 안내](README.md). S01~S09는 기존 발표 구성을 가리키며 25개 상세 주제는 질문 대응용이다. 이 문서는 실제 발표·공식 평가 완료를 의미하지 않는다.

## 01. 데이터베이스 설계 목적

**발표 핵심:** 사용자와 매장, 상담, 승인, 주문·예약 데이터를 안전하게 저장하고, 누가 어떤 일을 했는지를 설명할 수 있도록 업무별 책임을 나눈 설계이다.

고객이 AI에게 매장 정보를 물으면 사용자 ID를 확인한 후 승인된 범위에서 공개 상품 정보와 최근 상담을 읽는다. 상담 결과는 자기 이력에 남고, 명시적으로 공유한 매장 상담만 매장과 연결한다. 가입 승인과 실제 AI 사용 허용은 별도이며, 주문·예약은 AI 답변이 아니라 정해진 API를 통해 기록한다.

| 지켜야 할 요구 | 설계 책임 | 확인 근거 |
|---|---|---|
| 로그인 사용자별 대화 저장 | users, chats, sessions | [실제 상담 로직](../../src/backend/chatbot/app.py#L403-L502), [상담 시험](../../tests/test_app.py) |
| 매장 간 접근 분리 | stores, member_accounts, store_chat_context | [범위 검사](../../src/backend/chatbot/membership.py#L95-L98), [업무 시험](../../tests/test_business.py) |
| 승인과 이력 추적 | member_requests, member_audit, ai_access | [승인 처리](../../src/backend/chatbot/membership.py#L274-L308), [회원 시험](../../tests/test_membership.py) |

공식 [미션](../mission.md), [서비스 설명](../service.md), §24 V1. 발표 연결 S01·S03.

## 02. 데이터베이스 기술 선정

**발표 핵심:** SQLite는 별도 DB 서버가 필요하지 않아 이 미션의 설치·배포·시험에 적합하다. 동시 쓰기가 많아질 경우에는 서버형 데이터베이스 PostgreSQL을 검토한다.

| 항목 | SQLite(현재) | PostgreSQL(후보) |
|---|---|---|
| 설치·관리 | Python 내장 sqlite3, 파일 DB | 별도 서버, 인증·접속·운영 필요 |
| 배포 | Railway 영속 볼륨에 파일 유지 | 관리형/별도 DB 연결 |
| 동시 쓰기 | 쓰기 직렬화 및 짧은 트랜잭션에 의존 | 다중 연결·동시 처리에 적합한 구조, 별도 측정 필요 |
| 비용·복구 | 작은 서비스에 단순, 볼륨 유실 대비 필요 | 서버 비용 및 백업 정책 별도 |

현재 구현은 [연결 함수](../../src/backend/chatbot/store.py#L114-L126)와 [배포 정의](../../Dockerfile), [릴리스 기록](../evidence/b71-kp-release-20261216.md)에서 확인할 수 있다. 선정 근거와 실제 부하를 구분한다. §21 및 §24 V1·V3·V4. S03·S07.

## 03. 사용자 역할 및 비즈니스 모델

**발표 핵심:** 사용자의 신원은 하나의 users 행으로 관리하고, 업무 역할 및 상태는 member_accounts로 분리한다.

| 역할(실제 코드 값) | 업무 | 가입 승인 담당 |
|---|---|---|
| 고객(customer) | 개인/허용 매장 상담, 자기 예약·주문 | 소속 매장 점주 |
| 점주(store_owner) | 자기 매장·공개 상품·서비스 요청 관리 | 시스템 관리자 |
| 시스템 관리자(system_admin) | 점주 및 허용 범위 회원 관리, AI 사용 관리 권한 | 최고관리자 |
| 최고관리자(super_admin) | 상위 관리자 계정·승인 및 운영 관리 | 공개 가입 대상 아님; 관리 절차 |

회원 승인과 AI 권한은 독립한다. 자기 승인·승인 단계 건너뛰기·타 매장 고객 관리 금지는 서버에서 검사한다. 기존 계정의 호환 동작과 회원 기능 활성화 여부는 별도 정책이며, 위 표는 회원 관리 기능의 업무 모델이다.

[역할 판단 can_manage/can_decide](../../src/backend/chatbot/membership.py#L137-L167) · [기존 관리자 호환 판단 is_admin](../../src/backend/chatbot/store.py#L197-L206) · [회원 정책](../membership-roles.md). 검증 §24 V1: test_approval_chain_cannot_be_skipped_or_self_approved, test_membership_approval_is_independent_of_ai_approval. S04.

## 04. 전체 ERD 구성도

**발표 핵심:** 18개 물리 테이블을 하나의 사용자 중심 관계로 이해하고, 독립적인 설정 테이블 두 개도 포함하여 전체를 설명한다. 실제 외래키는 22개이며 업무상 연결과 외래키를 혼동하지 않는다.

```mermaid
erDiagram
    users["사용자 (users)"]
    credentials["사용자 인증 정보 (credentials)"]
    sessions["로그인 세션 (sessions)"]
    browser_sessions["브라우저 세션 (browser_sessions)"]
    chats["AI 상담 내역 (chats)"]
    admin_owner["기존 관리자 지정 (admin_owner)"]
    ai_access["사용자별 AI 권한 (ai_access)"]
    live_call_reservations["AI 호출 시도 기록 (live_call_reservations)"]
    stores["매장 (stores)"]
    store_catalogs["매장 상품·서비스 목록 (store_catalogs)"]
    store_chat_context["매장 공유 상담 연결 (store_chat_context)"]
    store_requests["매장 예약·주문 요청 (store_requests)"]
    chat_submissions["상담 제출 기록 (chat_submissions)"]
    member_accounts["회원 계정 및 상태 (member_accounts)"]
    member_requests["가입·역할 승인 신청 (member_requests)"]
    member_audit["회원 변경 감사 이력 (member_audit)"]
    ai_admin_limit["AI 호출 한도 설정 (ai_admin_limit)"] {
        INTEGER singleton PK "단일 행 키 : 값 1로 한도 설정 한 행 유지"
        INTEGER cap "호출 한도 : 관리자 지정 누적 호출 상한"
    }
    member_settings["회원 관리 설정 (member_settings)"] {
        TEXT key PK "설정 이름 : 회원 관리 설정 식별자"
        TEXT value "설정 값 : 회원 설정의 적용 값"
    }
    users ||--o| credentials : "인증정보"
    users ||--o{ sessions : "로그인"
    sessions ||--o| browser_sessions : "브라우저 세션"
    users ||--o{ chats : "상담"
    users ||--o| admin_owner : "기존 단일 관리자"
    users ||--o| ai_access : "AI 허용"
    users ||--o{ live_call_reservations : "호출 시도"
    users ||--o| stores : "소유"
    stores ||--o| store_catalogs : "카탈로그"
    chats ||--o| store_chat_context : "공유 범위"
    stores ||--o{ store_chat_context : "매장 상담"
    stores ||--o{ store_requests : "서비스 요청"
    users ||--o{ store_requests : "신청"
    users ||--o{ chat_submissions : "중복 방지"
    chats ||--o{ chat_submissions : "제출 연결"
    users ||--o| member_accounts : "회원 상태"
    stores |o--o{ member_accounts : "소속"
    users ||--o{ member_requests : "가입 역할 신청"
    stores |o--o{ member_requests : "신청 매장"
    users |o--o{ member_requests : "결정자"
    users ||--o{ member_audit : "수행자"
    users ||--o{ member_audit : "대상자"
```

| 책임 그룹 | 물리 테이블 수 |
|---|---:|
| 공통 사용자·회원 승인( users, member_accounts, member_requests, member_audit, member_settings ) | 5 |
| 인증·세션( credentials, sessions, browser_sessions ) | 3 |
| AI 권한·호출( admin_owner, ai_access, ai_admin_limit, live_call_reservations ) | 4 |
| 상담( chats, chat_submissions, store_chat_context ) | 3 |
| 매장·상품( stores, store_catalogs ) | 2 |
| 예약·주문( store_requests ) | 1 |
| 합계 | 18 |

FK만으로 부모 행의 존재를 확인하며, 역할과 같은 추가 의미는 코드에서 검사한다. `member_audit.request_id`는 문자열 추적 ID이지 member_requests에 대한 FK가 아니다. `admin_owner`는 전체 하나의 행만 가능하고 `chat_submissions.chat_id` 자체는 UNIQUE가 아니므로 물리적으로 상담에서 여러 제출 행이 가능하다. [DDL(데이터 정의 언어)](../../src/backend/chatbot/store.py#L6-L111) · [기존 상세 데이터 사전](../knowledge/database.md). §24 V1·V3·V4. S03.

## 05. 개념·논리·물리 데이터 모델

**발표 핵심:** 먼저 실제 업무를 이해하고, 다음에 관계와 키를 만들며, 마지막에 SQLite 테이블과 제약으로 구현한다.

| 개념(업무 용어) | 논리(관계) | 물리(구현) |
|---|---|---|
| 가입자와 회원 | 사용자 1 : 회원 0..1, 신청 0..N | users.id, member_accounts.user_id, member_requests.user_id |
| 점주와 매장 | 점주 1 : 매장 0..1 | stores.owner_user_id UNIQUE FK |
| 이용자와 상담 | 사용자 1 : 상담 0..N | chats.user_id FK |
| 매장에 공유한 상담 | 상담 1 : 매장 범위 0..1 | store_chat_context.chat_id PK/FK |
| 매장과 서비스 요청 | 매장 1 : 요청 0..N, 사용자 1 : 요청 0..N | store_requests.store_id 및 user_id FK |
| 서비스 상품 정보 | 매장 1 : 카탈로그 0..1 | store_catalogs.content(텍스트 JSON), revision |

주문 예시: 고객이 매장 메뉴를 선택 → 고객·매장·요청 키 관계 결정 → 실제 요청 행에 신청 내용과 가격 스냅샷 저장. 개념은 서비스 언어, 논리는 관계, 물리는 실제 자료형·키·인덱스이다. [데이터 사전](../knowledge/database.md) · [실제 DDL](../../src/backend/chatbot/store.py#L6-L111). §24 V1·V4. S03.

## 06. 테이블 명명 및 표준화

**발표 핵심:** 물리 이름을 당장 바꾸지 않고 업무 용어 사전과 조회용 별칭을 도입하면 기존 코드·데이터를 안전하게 유지하면서 사람이 읽기 쉽다.

| 현행 물리 이름 | 설명 또는 조회 뷰 후보(미적용) | 의미 |
|---|---|---|
| credentials | user_credentials | 사용자 인증 정보 |
| sessions | user_sessions | 사용자 로그인 세션 |
| member_requests | membership_requests | 가입·역할 승인 신청 |
| member_audit | membership_audit_logs | 회원 변경 감사 |
| ai_access | ai_user_permissions | 사용자별 AI 허용 |
| live_call_reservations | ai_call_reservations | AI 호출 한도 차감용 시도 기록 |
| chats | chat_messages | 질문+답변 한 쌍(개별 메시지 행 아님) |
| store_requests | store_service_requests | 매장 예약·주문 공통 요청 |

소문자와 밑줄(snake_case), 복수형 업무 이름, FK에는 대상명_id, 시간에는 _at, 상태값은 명시적인 업무 어휘를 권장한다. 기존 단일 행 정책·관계 테이블에는 예외가 있다. 이름을 바꾸는 것 자체는 성능 향상이 아니며, 같은 의미를 코드·DB·API·평가 문서에서 쓰는 것이 목표이다. [용어 사전](../knowledge/glossary.md) · [통합 설계 표준](../engineering-design-standard.md) · [별도 조회 뷰 후보 PR #40](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/pull/40). 후보는 운영 적용 및 API 접근 권한을 의미하지 않는다. 현행 DDL 검증 §24 V4, 후보 별도 검증. S03.

## 07. 회원 및 가입 승인 ERD

**발표 핵심:** 회원의 현재 상태와 가입·역할 신청 이력, 누가 처리했는지를 분리하여 변경 이유를 추적한다.

```mermaid
erDiagram
    users["사용자 (users)"] {
        INTEGER id PK "사용자 ID : 사용자를 고유하게 식별"
        TEXT name UK "로그인 이름 : 중복 없는 계정명"
    }
    member_accounts["회원 계정 및 상태 (member_accounts)"] {
        INTEGER user_id PK,FK "회원 ID : 사용자 계정과 연결"
        TEXT role "회원 역할 : 고객·점주·시스템·최고관리자"
        TEXT status "회원 상태 : 대기·승인·거절·정지"
        INTEGER store_id FK "소속 매장 ID : 연결된 매장(선택)"
        TEXT display_name "표시 이름 : 화면에 표시할 회원 이름"
        INTEGER legacy "기존 계정 여부 : 이전 계정 호환 표시"
        INTEGER revision "개정 번호 : 회원 수정 충돌 방지"
    }
    member_requests["가입·역할 승인 신청 (member_requests)"] {
        INTEGER id PK "신청 ID : 가입·역할 신청 식별자"
        INTEGER user_id FK "신청자 ID : 신청을 제출한 사용자"
        TEXT requested_role "희망 역할 : 신청한 회원 역할"
        INTEGER store_id FK "희망 매장 ID : 신청 대상 매장(선택)"
        TEXT store_name "신청 매장명 : 점주 가입 시 제출한 이름"
        TEXT description "매장 소개 : 가입 신청 시 제출한 설명"
        TEXT reason "신청 사유 : 가입·역할 신청 이유"
        TEXT state "신청 상태 : 대기·승인·거절"
        TEXT created_at "신청 시각 : 신청을 접수한 시각"
        TEXT decided_at "결정 시각 : 승인 또는 거절 시각(선택)"
        INTEGER decided_by FK "결정자 ID : 승인·거절 담당자(선택)"
        TEXT decision_reason "결정 사유 : 승인·거절 시 남긴 이유"
    }
    member_audit["회원 변경 감사 이력 (member_audit)"] {
        INTEGER id PK "감사 ID : 회원 변경 이력 식별자"
        INTEGER actor_id FK "수행자 ID : 변경을 실행한 사용자"
        INTEGER target_id FK "대상자 ID : 변경 대상 회원"
        TEXT action "변경 유형 : 승인·거절·수정 등 행위"
        TEXT previous "변경 전 정보 : 이전 회원 상태 JSON"
        TEXT current "변경 후 정보 : 이후 회원 상태 JSON"
        TEXT reason "변경 사유 : 수행자가 남긴 이유"
        TEXT request_id "추적 ID : API 요청 로그 연결용 식별자"
        TEXT created_at "기록 시각 : 감사 이력 생성 시각"
    }
    stores["매장 (stores)"] {
        INTEGER id PK "매장 ID : 매장을 고유하게 식별"
        INTEGER owner_user_id FK,UK "점주 ID : 매장을 소유한 사용자"
        TEXT name "매장 이름 : 고객에게 표시하는 상호"
        TEXT description "매장 소개 : 매장의 설명 정보"
    }
    member_settings["회원 관리 설정 (member_settings)"] {
        TEXT key PK "설정 이름 : 회원 관리 설정 식별자"
        TEXT value "설정 값 : 회원 설정의 적용 값"
    }
    users ||--o| member_accounts : "현재 회원"
    users ||--o{ member_requests : "신청자"
    users |o--o{ member_requests : "결정자"
    users ||--o{ member_audit : "수행자"
    users ||--o{ member_audit : "대상자"
    stores |o--o{ member_accounts : "소속"
    stores |o--o{ member_requests : "희망 매장"
```

업무 흐름: 가입 신청 → 자격 확인 → users/credentials/member_accounts/member_requests를 한 트랜잭션에 저장 → 담당자가 승인·거절 → 역할·소속 검증 → 승인 상태와 감사 이력 동시 반영. 점주 역할 승인 시 매장 행을 생성한다(기존 소유 행과의 충돌은 고유키 제약 적용). 회원 상태는 pending(대기), approved(승인), rejected(거절), suspended(정지)이며 신청 상태는 정지를 포함하지 않는다. 기존 역할 변경은 승인 전 기존 역할을 유지한다.

실제 구현: [apply_signup](../../src/backend/chatbot/membership.py#L115-L128) → [can_decide](../../src/backend/chatbot/membership.py#L158-L167) → [decide](../../src/backend/chatbot/membership.py#L274-L308) → [audit](../../src/backend/chatbot/membership.py#L170-L172). API: POST /api/auth/register, POST /api/member-requests/{rid}/decision, PATCH /api/members/{uid}. 중복 대기 신청은 부분 고유 인덱스가 막으며 승인 재요청과 수정 충돌도 코드에서 확인한다. 검증 V1: test_concurrent_approval_creates_exactly_one_store_and_audit, test_role_change_keeps_old_role_until_correct_upper_approval. S04.

## 08. 인증 및 세션 관리 ERD

**발표 핵심:** 사용자의 신원, 비밀번호 검증 자료, 로그인 세션, 브라우저 활동을 각각 분리하여 로그인 유지와 로그아웃을 안전하게 관리한다.

```mermaid
erDiagram
    users["사용자 (users)"] {
        INTEGER id PK "사용자 ID : 사용자를 고유하게 식별"
        TEXT name UK "로그인 이름 : 중복 없는 계정명"
    }
    credentials["사용자 인증 정보 (credentials)"] {
        INTEGER user_id PK,FK "사용자 ID : 인증 정보의 소유자"
        BLOB salt "솔트 : 비밀번호 해시용 난수"
        BLOB digest "비밀번호 해시 : 원문 대신 저장하는 검증값"
        INTEGER rounds "반복 횟수 : 비밀번호 해시 계산 횟수"
    }
    sessions["로그인 세션 (sessions)"] {
        TEXT token_hash PK "토큰 해시 : 로그인 토큰의 검증값"
        INTEGER user_id FK "사용자 ID : 로그인한 계정"
        REAL expires_at "만료 시각 : 세션의 유효 기간 끝"
    }
    browser_sessions["브라우저 세션 (browser_sessions)"] {
        TEXT token_hash PK,FK "토큰 해시 : 연결된 로그인 세션"
        REAL created_at "생성 시각 : 브라우저 세션 시작"
        REAL absolute_expires_at "절대 만료 시각 : 갱신 불가능한 최종 만료"
        REAL last_activity_at "최근 활동 시각 : 마지막 명시적 활동"
    }
    users ||--o| credentials : "비밀번호 검증"
    users ||--o{ sessions : "로그인 단위"
    sessions ||--o| browser_sessions : "활동과 만료"
```

회원 가입 시 비밀번호 원문 대신 난수 salt와 PBKDF2-HMAC-SHA256 해시(600,000회)를 저장한다. 로그인은 검증 후 임의 토큰을 생성, DB에는 토큰 해시를 저장한다. 브라우저 세션은 활동 만료와 절대 만료 중 짧은 유효 기간을 사용한다. 로그아웃은 해당 세션을 제거하고 연결된 browser_sessions는 FK CASCADE로 삭제된다. 승인 상태는 보호 API에서 다시 확인한다.

[Auth.register/login/require_user/logout](../../src/backend/chatbot/auth.py#L20-L80) · [브라우저 세션](../../src/backend/chatbot/browser_sessions.py#L10-L57) · [API 로그인·세션](../../src/backend/chatbot/app.py#L261-L315). API: POST /api/auth/login, GET·POST /api/auth/session, POST /api/auth/logout. 검증 V1: test_cookie_restores_identity_without_revealing_session_token, test_idle_expiry_cannot_be_revived_and_clears_cookie, test_sessions_are_independent_revocable_and_expire. 운영 증거 V5는 최고관리자에 한함. S04.

## 09. AI 권한 및 호출 관리 ERD

**발표 핵심:** 회원 가입 승인이 곧 유료 AI 사용 허용이 아니다. 사용 권한, 누적 호출 한도, 호출 시도 기록을 분리해 통제한다.

```mermaid
erDiagram
    users["사용자 (users)"] {
        INTEGER id PK "사용자 ID : 사용자를 고유하게 식별"
        TEXT name UK "로그인 이름 : 중복 없는 계정명"
    }
    admin_owner["기존 관리자 지정 (admin_owner)"] {
        INTEGER singleton PK "단일 행 키 : 값 1로 관리자 지정 한 행 유지"
        INTEGER user_id FK "관리자 ID : 기존 방식으로 지정한 관리자"
    }
    ai_access["사용자별 AI 권한 (ai_access)"] {
        INTEGER user_id PK,FK "사용자 ID : AI 사용 권한 대상"
        INTEGER allowed "AI 허용 여부 : 1 허용, 0 차단"
    }
    live_call_reservations["AI 호출 시도 기록 (live_call_reservations)"] {
        INTEGER id PK "호출 시도 ID : 한도 차감 기록 식별자"
        INTEGER user_id FK "사용자 ID : AI 호출 시도 요청자"
        TEXT created_at "예약 시각 : 호출 전 시도를 기록한 시각"
    }
    ai_admin_limit["AI 호출 한도 설정 (ai_admin_limit)"] {
        INTEGER singleton PK "단일 행 키 : 값 1로 한도 설정 한 행 유지"
        INTEGER cap "호출 한도 : 관리자 지정 누적 호출 상한"
    }
    users ||--o| admin_owner : "호환 관리자"
    users ||--o| ai_access : "AI 권한"
    users ||--o{ live_call_reservations : "호출 시도"
```

관리 모드에서는 ai_access.allowed가 1이어야 하며 정책 한도와 서버 설정 한도 중 작은 수를 적용한다. 다른 모드에서는 설정의 허용 사용자 목록을 검사한다. `live_max_calls`가 설정된 상담 경로에서 외부 호출 전 시도를 예약한다. 호출 실패·시간 초과도 사용량에 포함되므로 이 테이블은 성공한 답변 수가 아니다. 날짜별 자동 초기화나 결제금액 계산 테이블도 아니다.

실제 코드 발췌([store.py](../../src/backend/chatbot/store.py#L180-L194)):

```python
        used = db.execute("SELECT COUNT(*) FROM live_call_reservations").fetchone()[0]
        if used >= limit:
            return False
        db.execute("INSERT INTO live_call_reservations(user_id, created_at) VALUES (?, ?)",
                   (user_id, datetime.now(timezone.utc).isoformat()))
        return True
```

앞부분의 BEGIN IMMEDIATE부터 위 삽입까지 하나의 트랜잭션이므로 경쟁 요청이 같은 잔여 한도를 중복으로 차감하지 않도록 한다. [실제 관리 API](../../src/backend/chatbot/app.py#L374-L402) · [한도 적용 상담](../../src/backend/chatbot/app.py#L473-L480) · [AI 어댑터](../../src/backend/chatbot/provider.py#L57-L92). API: POST /api/admin/users/{target}/approval, POST /api/admin/limit, POST /api/chat. V1: test_grant_revoke_and_durable_limit, test_atomic_reservation, test_access_attempt_cap_failure_replay_and_restart. 실제 유료 AI 재검증은 하지 않았다. S06·S07.

## 10. AI 상담 관리 ERD

**발표 핵심:** 질문·답변 한 쌍을 하나의 상담으로 저장하고, 제출 ID로 완료된 요청의 중복 저장을 막으며, 매장 공유 여부를 별도로 관리한다.

```mermaid
erDiagram
    users["사용자 (users)"] {
        INTEGER id PK "사용자 ID : 사용자를 고유하게 식별"
        TEXT name UK "로그인 이름 : 중복 없는 계정명"
    }
    chats["AI 상담 내역 (chats)"] {
        INTEGER id PK "상담 ID : 질문과 답변 한 쌍의 식별자"
        INTEGER user_id FK "사용자 ID : 상담의 소유자"
        TEXT created_at "상담 시각 : 질문과 답변 저장 시각"
        TEXT question "질문 : 사용자가 입력한 내용"
        TEXT answer "답변 : AI가 반환한 내용"
    }
    chat_submissions["상담 제출 기록 (chat_submissions)"] {
        INTEGER user_id PK,FK "사용자 ID : 상담을 제출한 사용자"
        TEXT submission_id PK "제출 ID : 사용자별 중복 상담 방지"
        INTEGER chat_id FK "상담 ID : 완료된 질문과 답변 연결"
    }
    store_chat_context["매장 공유 상담 연결 (store_chat_context)"] {
        INTEGER chat_id PK,FK "상담 ID : 공유에 동의한 상담"
        INTEGER store_id FK "매장 ID : 상담이 공유된 매장"
    }
    stores["매장 (stores)"] {
        INTEGER id PK "매장 ID : 매장을 고유하게 식별"
        INTEGER owner_user_id FK,UK "점주 ID : 매장을 소유한 사용자"
        TEXT name "매장 이름 : 고객에게 표시하는 상호"
        TEXT description "매장 소개 : 매장의 설명 정보"
    }
    users ||--o{ chats : "본인 상담"
    users ||--o{ chat_submissions : "제출 식별"
    chats ||--o{ chat_submissions : "완료 상담"
    chats ||--o| store_chat_context : "공유 범위"
    stores ||--o{ store_chat_context : "매장"
```

개인 상담에는 store_chat_context 행이 없고, 매장 상담은 명시적인 공유 동의를 받는다. 조회는 사용자 ID와 매장 범위로 나누며 최근 세 쌍을 AI 문맥으로 준비한다. 같은 사용자·제출 ID·질문·범위가 이미 완료되면 답변을 재사용한다. ID는 같으나 질문/범위가 다르면 409(충돌)이다. 처리 중 중복은 현재 단일 프로세스 active_users에서 방지한다. 외부 AI 호출 이후 반드시 인증·매장 권한을 다시 확인한 다음 세 테이블을 한 트랜잭션에 저장한다. 외부 호출 자체의 전 구간 정확히 한 번 실행을 보장하지는 않는다.

실제 조회 코드 발췌([store.py](../../src/backend/chatbot/store.py#L137-L147)):

```python
        args = [user_id, store_id]
        query = ("SELECT c.id,c.created_at,c.question,c.answer FROM chats c "
                 "LEFT JOIN store_chat_context sc ON sc.chat_id=c.id "
                 "WHERE c.user_id=? AND sc.store_id IS ? ")
```

SQLite의 IS 비교로 개인 상담 NULL과 특정 매장 범위를 구분한다. [load_chat/save_chat/chat](../../src/backend/chatbot/app.py#L418-L502) · [ChatStore.find_submission/save](../../src/backend/chatbot/store.py#L154-L177) · [build_messages](../../src/backend/chatbot/provider.py#L10-L34). API: POST /api/chat, GET /api/me/chats. V1: test_completed_submission_replay_is_scoped_and_avoids_provider, test_context_history_isolation_and_persistence, test_store_scope_is_rechecked_after_provider_before_saving. V2 합성 부하. S05·S06.

## 11. 매장 및 상품 관리 ERD

**발표 핵심:** 점주 한 명이 최대 한 매장을 소유하며, 매장에 공개 상품·서비스 정보를 하나의 개정 가능한 문서로 보관한다.

```mermaid
erDiagram
    users["사용자 (users)"] {
        INTEGER id PK "사용자 ID : 사용자를 고유하게 식별"
        TEXT name UK "로그인 이름 : 중복 없는 계정명"
    }
    stores["매장 (stores)"] {
        INTEGER id PK "매장 ID : 매장을 고유하게 식별"
        INTEGER owner_user_id FK,UK "점주 ID : 매장을 소유한 사용자"
        TEXT name "매장 이름 : 고객에게 표시하는 상호"
        TEXT description "매장 소개 : 매장의 설명 정보"
    }
    store_catalogs["매장 상품·서비스 목록 (store_catalogs)"] {
        INTEGER store_id PK,FK "매장 ID : 카탈로그 소유 매장"
        INTEGER revision "개정 번호 : 동시 수정 충돌 방지"
        TEXT content "카탈로그 내용 : 상품·FAQ 등 JSON 정보"
    }
    users ||--o| stores : "소유"
    stores ||--o| store_catalogs : "상품 서비스 목록"
```

content는 JSON(구조화 문자열)이며 별도의 상품/FAQ 테이블이 없다. Catalog 모델에서 메뉴 키의 고유성 및 형식 등을 검사한다. 카탈로그가 없으면 개정 번호 0과 빈 기본값을 반환하며, 쓰기 시 자기 매장인지 확인 후 기존 revision과 받은 revision을 비교한다. 다르면 409, 같으면 갱신하며 개정 번호를 1 증가시킨다. 공개 조회는 판매 가능 메뉴만 전달하며 AI에 제공하는 매장 문맥을 1,800바이트 이내로 제한한다. 사람이 설명할 때는 JSON 내부 menu와 faq를 논리 개념으로 부르고 물리 테이블이라고 하지 않는다.

[매장 소유 확인](../../src/backend/chatbot/shops.py#L24-L32) · [get_catalog/public_catalog/prompt_context](../../src/backend/chatbot/business.py#L87-L127) · [save_catalog](../../src/backend/chatbot/business.py#L177-L194). API: GET /api/stores/{sid}/catalog, GET·PUT /api/owner/catalog. V1: test_catalog_revision_scope_and_public_filter. S05.

## 12. 예약 및 주문 관리 ERD

**발표 핵심:** 예약과 주문은 업무 공통점이 많아 하나의 store_requests로 관리하고 kind에 따라 내용과 검증을 달리한다.

```mermaid
erDiagram
    users["사용자 (users)"] {
        INTEGER id PK "사용자 ID : 사용자를 고유하게 식별"
        TEXT name UK "로그인 이름 : 중복 없는 계정명"
    }
    store_requests["매장 예약·주문 요청 (store_requests)"] {
        INTEGER id PK "요청 ID : 예약 또는 주문 식별자"
        INTEGER store_id FK "매장 ID : 요청을 접수한 매장"
        INTEGER user_id FK "사용자 ID : 서비스 요청을 제출한 계정"
        TEXT request_key "요청 키 : 사용자별 중복 요청 방지"
        TEXT kind "요청 유형 : 예약 또는 주문 구분"
        TEXT state "처리 상태 : 대기·승인·거절·완료·취소"
        TEXT payload "요청 내용 : 제출 당시 요청 JSON"
        TEXT snapshot "당시 정보 : 예약 내용 또는 주문 가격·수량"
        TEXT created_at "접수 시각 : 요청을 처음 저장한 시각"
        TEXT updated_at "수정 시각 : 요청 상태를 마지막 변경한 시각"
    }
    stores["매장 (stores)"] {
        INTEGER id PK "매장 ID : 매장을 고유하게 식별"
        INTEGER owner_user_id FK,UK "점주 ID : 매장을 소유한 사용자"
        TEXT name "매장 이름 : 고객에게 표시하는 상호"
        TEXT description "매장 소개 : 매장의 설명 정보"
    }
    users ||--o{ store_requests : "요청자"
    stores ||--o{ store_requests : "접수 매장"
```

`UNIQUE(user_id,request_key)`로 중복 요청을 구분한다. 같은 내용과 매장의 재요청은 기존 응답, 다른 내용은 409이다. 예약은 현재 시각 이후 90일 이내, 주문은 판매 가능 메뉴와 예상 가격 일치를 확인한다. 주문 당시 가격·수량·총액과 예약 당시 요청 정보를 snapshot에 저장하므로 이후 카탈로그 변경으로 과거 신청 내용이 바뀌지 않는다. 결제 완료나 일정 확정은 자동으로 주장하지 않는다.

```mermaid
stateDiagram-v2
    [*] --> pending
    pending --> accepted : 점주 승인
    pending --> rejected : 점주 거절
    pending --> cancelled : 고객 취소
    accepted --> completed : 점주 완료
    accepted --> cancelled : 점주 취소
    rejected --> [*]
    completed --> [*]
    cancelled --> [*]
```

같은 상태 요청의 재생은 허용될 수 있으나 종료 상태에서 다른 상태로 다시 열지 않는다. [create_request](../../src/backend/chatbot/business.py#L196-L234) · [상태 규칙](../../src/backend/chatbot/business.py#L130-L139) · [고객 취소·점주 처리](../../src/backend/chatbot/business.py#L236-L294). API: POST /api/stores/{sid}/requests, GET /api/me/store-requests, POST /api/me/store-requests/{rid}/cancel, GET /api/owner/requests, PUT /api/owner/requests/{rid}. V1: test_order_price_idempotency_and_state_isolation, test_reservation_validation_cancel_and_counts. S05.

## 13. 데이터 사전

**발표 핵심:** 이름만으로 파악하기 어려운 의미와 타입·제약·기본값을 데이터 사전에서 설명한다. 감사 이력과 과거 요청은 단순 중복으로 보지 않는다.

아래 표의 N=필수 NOT NULL(명시된 경우), P=기본키, F=외래키, U=고유키, D=기본값이다. PK의 별도 명시 NN 여부 등 SQLite 특성은 실제 DDL을 따른다. 장별 상세 ERD에서 전체 필드의 선언 자료형을 볼 수 있다.

| 테이블 | 책임 | 필드 의미·주요 제약 및 기본값 |
|---|---|---|
| users | 사용자 식별 | id(P, INTEGER), name(로그인명 TEXT, U/N) |
| credentials | 비밀번호 검증 | user_id(P/F), salt·digest(BLOB N), rounds(반복 횟수 INTEGER N) |
| sessions | 로그인 인증 | token_hash(TEXT P), user_id(F/N), expires_at(만료 REAL N) |
| browser_sessions | 브라우저 활동 | token_hash(P/F, 삭제 CASCADE), created_at·absolute_expires_at·last_activity_at(REAL N) |
| chats | 질문·답변 한 쌍 | id(P), user_id(F/N), created_at·question·answer(TEXT N) |
| admin_owner | 호환 관리자 지정 | singleton(P, CHECK=1), user_id(F/N) |
| ai_access | 개인 AI 허용 | user_id(P/F), allowed(INTEGER N, 0/1) |
| ai_admin_limit | 전체 호출 정책 | singleton(P, CHECK=1), cap(INTEGER N, 0~100) |
| live_call_reservations | 호출 시도 원장 | id(P), user_id(F/N), created_at(TEXT N) |
| stores | 매장 정보 | id(P), owner_user_id(F/U/N), name(TEXT N, 1~100자 trim), description(TEXT N, D='', 최대 1000자) |
| store_catalogs | 개정된 카탈로그 | store_id(P/F), revision(INTEGER N, 양수), content(TEXT N, JSON) |
| store_chat_context | 공유 범위 | chat_id(P/F), store_id(F/N) |
| store_requests | 서비스 신청 | id(P), store_id·user_id(F/N), request_key(TEXT N, 사용자와 복합 U), kind·state(TEXT N, 값 제한), payload·snapshot(TEXT N, JSON), created_at·updated_at(TEXT N) |
| chat_submissions | 완료 제출 재생 | user_id(F/N), submission_id(TEXT N), 두 필드 복합 P, chat_id(F/N) |
| member_settings | 회원 설정 | key(TEXT P), value(TEXT N) |
| member_accounts | 현재 회원 | user_id(P/F), role·status(TEXT N, 값 제한), store_id(F, 선택), display_name(TEXT N D=''), legacy(INTEGER N D=0, 0/1), revision(INTEGER N D=1) |
| member_requests | 신청·결정 이력 | id(P), user_id(F/N), requested_role·state(TEXT N, 값 제한), store_id(F, 선택), store_name·description·reason·decision_reason(TEXT N D=''), created_at(TEXT N), decided_at(TEXT, 선택), decided_by(F, 선택) |
| member_audit | 변경·감사 이력 | id(P), actor_id·target_id(F/N), action·previous·current·reason·request_id·created_at(TEXT N); previous/current는 변경 전후 JSON 문자열 |

정책: 별도의 기본값이 없는 필드는 앱이 명시적으로 전달하고 선택 필드는 NULL을 사용할 수 있다. 시간의 REAL은 세션의 숫자 시각, TEXT는 앱에서 생성하는 UTC 시각 문자열 등 테이블 목적을 따른다. 각 값의 상세 허용 범위는 §7~12 및 [전체 데이터 사전](../knowledge/database.md), [실제 DDL](../../src/backend/chatbot/store.py#L6-L111)을 함께 확인한다. §24 V4. S03.

## 14. 데이터베이스 정규화

**발표 핵심:** 정규화는 관계를 명확하게 하고 변경 시 불필요한 중복을 줄이는 방법이다. 테이블 수가 적다는 것 자체가 설계 품질이나 성능을 뜻하지 않는다.

| 원칙 | 현행 적용 예 | 주의점 |
|---|---|---|
| 제1정규형(1NF) | 식별자·역할·시간 등을 컬럼으로 나눠 행을 식별 | content/payload/snapshot 등 JSON은 내부 반복 값을 가진 의도적 문서 저장이며 완전한 관계형 1NF라고 주장하지 않음 |
| 제2정규형(2NF) | chat_submissions는 사용자와 제출 ID의 조합으로 완료 상담을 식별 | 복합 P의 전체 키에 대한 업무 의존 관계를 점검; 사용자/상담 소유 일치는 조인 및 앱에서 확인 |
| 제3정규형(3NF) | 매장 설명을 상담마다 반복 저장하지 않고 stores를 참조, 인증과 회원 상태를 별도 관리 | 모든 함수 종속 관계가 형식적으로 증명된 것은 아님 |
| 의도적 중복/스냅샷 | store_requests.snapshot, member_audit.previous/current | 과거 시점의 업무 사실을 재현하기 위한 값; 현재 카탈로그와 개별 변경 목적이 다름 |

예: 상품 가격을 stores에 넣고 모든 상담·주문에 현재 가격을 복제하면 변경 시 불일치한다. 현재 상품은 카탈로그에서 조회하되 주문 시점 가격은 스냅샷으로 고정하는 것이 타당하다.

테이블 감축 우선순위: ① 예약과 주문처럼 공통 책임이 이미 합쳐진 구조 유지 ② 조회 뷰와 데이터 사전으로 읽기 관점 통합 ③ 1:1 테이블의 실제 책임·접근권한·변경주기·부하를 평가한 뒤 통합 여부 결정. credentials와 users를 무작정 합치거나 감사 이력과 현재 회원 상태를 합치면 보안·추적 책임이 약해질 수 있다. [실제 DDL](../../src/backend/chatbot/store.py#L6-L111) · [요청 스냅샷 코드](../../src/backend/chatbot/business.py#L218-L231) · [개선 계획](../engineering-improvement-plan.md). §24 V1·V4. S03.

## 15. 데이터 무결성

**발표 핵심:** 데이터 무결성은 값과 관계가 항상 유효한 상태를 유지하도록 하는 것이다. DB 제약과 업무 코드를 함께 사용한다.

| 제약 | 실제 예 | 보호 효과 |
|---|---|---|
| 기본키(PK) | users.id, chat_submissions의 복합 키 | 행을 고유하게 식별 |
| 외래키(FK) | chats.user_id, stores.owner_user_id | 존재하지 않는 사용자 참조 방지 |
| 고유키(UNIQUE) | users.name, stores.owner_user_id, store_requests의 사용자+키 | 중복 계정/소유/요청 방지 |
| 값 범위(CHECK) | allowed 0/1, cap 0~100, role/status/kind/state | 허용 값 외 저장 방지 |
| 부분 고유 인덱스 | member_one_pending | 사용자당 pending 신청 최대 1건 |
| 애플리케이션 검증 | 승인 단계, 소유 매장, 상태 전환, 가격 | FK나 CHECK로 표현하지 않은 업무 조건 |

실제 DB 연결 코드([store.py](../../src/backend/chatbot/store.py#L120-L126)):

```python
@contextmanager
def connect(path: Path):
    """Open an existing DB; commit or roll back the caller-owned transaction."""
    uri = path.resolve().as_uri() + "?mode=rw"
    with closing(sqlite3.connect(uri, uri=True, timeout=2)) as db, db:
        db.execute("PRAGMA foreign_keys = ON")
        yield db
```

런타임은 기존 DB만 열고, 연결마다 FK를 켜며 예외 발생 시 트랜잭션을 되돌린다. 초기화 함수는 별도로 존재한다. 매장 소속 사용자가 올바른 역할인지, chat_submissions.user_id가 연결 상담 소유자와 같은지는 FK만으로 충분히 보장되지 않는다. 해당 조인·권한 코드 유지가 중요하며 향후 복합 제약 도입은 호환성 조사 후 결정한다. [실제 DDL](../../src/backend/chatbot/store.py#L6-L111) · [소유권 조인](../../src/backend/chatbot/store.py#L154-L160). V1·V2·V4. S03·S07.

## 16. 비즈니스 로직과 데이터 흐름

**발표 핵심:** 사용자 요청을 화면에서 직접 DB에 쓰지 않는다. 서버가 인증·권한·업무 조건을 확인한 뒤 데이터 접근 함수를 통해 저장한다.

```mermaid
flowchart TD
    UI["고객 화면: 질문·매장 공유 여부·제출 ID"] --> API["POST /api/chat"]
    API --> AUTH["Auth.require_user: 로그인·회원 상태"]
    AUTH --> SCOPE["load_chat: 소속·범위·완료 제출 조회"]
    SCOPE --> REPLAY{"완료된 같은 제출?"}
    REPLAY -->|같은 질문과 범위| OLD["기존 답변 반환"]
    REPLAY -->|다름| CONFLICT["409 충돌"]
    REPLAY -->|신규| CAP["설정된 경우 AI 권한·호출 한도 차감 예약"]
    CAP --> PROVIDER["AsyncProvider: 최근 문맥으로 답변 요청"]
    PROVIDER -->|실패| ERROR["정해진 오류 응답; 상담 미저장"]
    PROVIDER -->|성공| RECHECK["save_chat: 인증·매장 권한 재검사"]
    RECHECK --> SAVE["ChatStore.save: chats 및 선택 연결 행 저장"]
    SAVE --> COMMIT["커밋 후 답변 표시"]
```

가입·승인과 예약·주문 역시 화면 → API → 역할/상태 확인 → 원자적 저장 → 응답 흐름을 따른다. 상담 실패 시 상담 행을 남기지 않지만 이미 예약한 실제 AI 호출 시도는 한도에 남는다. AI의 텍스트 답변이 주문 상태를 직접 바꾸지는 않는다. [업무 흐름 전체](../knowledge/code-flow.md) · [상담 함수](../../src/backend/chatbot/app.py#L418-L502) · [실제 AI 오류 처리](../../src/backend/chatbot/provider.py#L64-L92). V1: test_provider_failures_and_recovery, test_logout_before_save_prevents_write. S04~S06.

## 17. ERD·API·소스 코드 관계

**발표 핵심:** 평가자가 임의의 테이블을 가리키면 어떤 API와 함수가 데이터를 읽고 쓰며 어떤 시험으로 보호되는지 바로 이동할 수 있다.

아래 KN은 기존 [구조화 지식 추적표](../knowledge/traceability.yaml)의 대표 업무 흐름이다. 공식 평가 ID와 상태는 [평가 추적표](../evaluation/traceability.md)를 확인하며, 이 표의 V1은 §24의 기준 제품 CI 근거이다.

| 업무 / 평가 연결 | 주요 테이블 | API | 실제 함수·시험 파일 |
|---|---|---|---|
| KN01 회원 승인 / E21·E23 | users, credentials, member_accounts, member_requests, member_audit, stores | POST /api/auth/register, POST /api/member-requests/{rid}/decision | [apply_signup·decide](../../src/backend/chatbot/membership.py#L115-L128) · [decide](../../src/backend/chatbot/membership.py#L274-L308), [회원 시험](../../tests/test_membership.py), [브라우저](../../tests/test_membership_browser.py) |
| KN02 인증 / E21·E22·E24 | users, credentials, sessions, browser_sessions, member_accounts | POST /api/auth/login, GET·POST /api/auth/session, POST /api/auth/logout | [Auth](../../src/backend/chatbot/auth.py), [browser_session](../../src/backend/chatbot/browser_sessions.py), [세션 시험](../../tests/test_browser_sessions.py) |
| KN03 상담 / E01·E02·E28·E43·E44 | chats, chat_submissions, store_chat_context, member_accounts, store_catalogs | POST /api/chat, GET /api/me/chats | [chat](../../src/backend/chatbot/app.py#L444-L502), [ChatStore](../../src/backend/chatbot/store.py#L133-L177), [상담 시험](../../tests/test_app.py) |
| KN04 AI 권한 / E10~E13·E44 | ai_access, ai_admin_limit, live_call_reservations, member_accounts | POST /api/admin/users/{target}/approval, POST /api/admin/limit | [reserve_live_call](../../src/backend/chatbot/store.py#L180-L194), [관리 시험](../../tests/test_account_admin.py), [한도 시험](../../tests/test_live_guard.py) |
| 매장·카탈로그 | stores, store_catalogs | GET /api/stores/{sid}/catalog, PUT /api/owner/catalog | [save_catalog](../../src/backend/chatbot/business.py#L177-L194), [업무 시험](../../tests/test_business.py) |
| 예약·주문 | store_requests, stores, users | POST /api/stores/{sid}/requests, PUT /api/owner/requests/{rid} | [create_request](../../src/backend/chatbot/business.py#L196-L234), [transition_request](../../src/backend/chatbot/business.py#L267-L294), [업무 시험](../../tests/test_business.py) |
| 운영 복구 | 전체 18개 | GET /readyz | [connect/initialize](../../src/backend/chatbot/store.py#L114-L126), [release_backup](../../src/backend/chatbot/release_backup.py), [CI 컨테이너 시험](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/actions/runs/49578141507/job/152661776017) |

발표 실습: 회원 신청 테이블 클릭 → §7 관계·상태 확인 → decide 함수의 역할 조건 확인 → 동일 승인 경쟁 시험 결과 확인 → S04 설명. [KN 추적 전체](../knowledge/traceability.yaml)는 초기 추적 자체의 검증 상태를 별도로 표시하므로 전체 검증 PASS라는 뜻은 아니다. 공식 평가 문항·배점을 추가하지 않는다. S03~S09.

## 18. 데이터베이스 보안

**발표 핵심:** 비밀번호·세션·사용자 데이터는 서로 다른 책임으로 관리하고 서버에서 로그인, 권한, 요청 범위를 매번 검증한다.

| 위협/관심사 | 현재 보호 방법 | 근거 |
|---|---|---|
| 비밀번호 유출 | salt 및 반복 해시, 비밀번호 원문 저장 금지 | [Auth](../../src/backend/chatbot/auth.py#L20-L59) |
| 토큰 탈취 | 세션 토큰 해시; 공개 호스트 Secure(HTTPS)·HttpOnly(스크립트 접근 차단)·SameSite(다른 사이트에서 전송 제한) 쿠키 | [cookie_options](../../src/backend/chatbot/browser_sessions.py#L10-L25), [로그인 응답](../../src/backend/chatbot/app.py#L276-L291) |
| 사이트 간 요청 위조(CSRF) | 쿠키 변경 요청에서 동일 출처와 CSRF 토큰 검사 | [요청 경계](../../src/backend/chatbot/app.py#L125-L169) |
| 다른 사용자/매장 데이터 접근 | 서버의 역할 기반 접근 제어(RBAC), 사용자 및 매장 범위 재확인 | [회원 범위](../../src/backend/chatbot/membership.py#L95-L98), [상담 조회](../../src/backend/chatbot/app.py#L403-L442) |
| SQL 주입 | SQL 값은 ? 자리표시자로 전달; 동적 SQL 조각은 코드 정의 범위 검토 | [조회·저장](../../src/backend/chatbot/store.py#L137-L177) |
| 프롬프트 공격·민감정보 | 공개 매장 사실만 제한 제공, 이력·JSON을 신뢰하지 않는 데이터로 지시, 비공개 정보 노출·업무 완료 주장 금지 | [build_messages](../../src/backend/chatbot/provider.py#L10-L34), [prompt_context](../../src/backend/chatbot/business.py#L106-L127) |
| 운영 복사본 노출 | 동일 볼륨의 비공개 디렉터리 및 모드 0600 백업 | [backup_existing_database](../../src/backend/chatbot/release_backup.py#L33-L80) |

V1: test_auth_validation_and_sensitive_fields, test_csrf_missing_wrong_origin_and_non_ascii_are_denied_without_writes, test_owner_scope_applies_to_listing_edits_approvals_chats_and_orders. V5: 비인증 접근 401, 최고관리자 세션 확인. 암호화 저장 전면 적용, 외부 침투 시험, 프롬프트 공격 완전 차단, 개인정보보호 법규 적합성은 검증한 것으로 주장하지 않는다. S07.

## 19. 트랜잭션 및 동시성 관리

**발표 핵심:** 트랜잭션은 서로 연결된 DB 작업을 하나의 단위로 처리하는 것이다. 여러 사용자가 접근할 때도 일부 데이터만 저장되거나 중복 승인되지 않도록 보호한다.

| 업무 | 현재 제어 | 예상 충돌 처리 |
|---|---|---|
| 가입·역할 승인 | BEGIN IMMEDIATE 및 신청 상태 확인 | 신청·회원·감사 이력 일치, 중복 승인 방지 |
| AI 호출 한도 | 쓰기 잠금 안에서 COUNT 후 INSERT | 한도 소진 429, 비허용 403 |
| 상담 | 단일 프로세스 active_users + 완료 제출 복합 PK + 저장 직전 권한 재확인 | 처리 중 409·완료 재생, DB 오류 시 롤백 |
| 카탈로그·회원 수정 | 쓰기 트랜잭션과 개정 번호 | 오래된 revision 409 |
| 예약·주문 | 요청 키 고유성 및 상태 전환 검사 | 중복 재생 또는 409 |

[호출 예약](../../src/backend/chatbot/store.py#L180-L194) · [상담 저장](../../src/backend/chatbot/app.py#L433-L502) · [승인·회원 수정](../../src/backend/chatbot/membership.py#L274-L325) · [요청 변경](../../src/backend/chatbot/business.py#L177-L294). 외부 AI 통신 중에는 DB 쓰기 트랜잭션을 잡고 있지 않도록 인증·문맥 읽기·AI 호출·저장을 나눈다. SQLite 연결 대기는 현재 timeout=2초이며 무한 대기하지 않는다. 여러 프로세스/서버에서 active_users가 공유되지 않으므로 지금은 단일 worker/replica 운영 기록을 유지한다. 분산 잠금 없는 다중 서버 중복 호출 방지는 미검증이다.

V1: test_db_write_failure_rolls_back_and_retry_recovers, test_inflight_user_is_serialized_while_other_user_is_served, test_atomic_reservation, test_concurrent_approval_creates_exactly_one_store_and_audit. V2: 합성 동시 사용자 요청. S07.

## 20. 인덱스 및 검색 성능

**발표 핵심:** 인덱스는 자주 찾는 데이터의 검색 경로를 줄이는 보조 구조이다. 현재 실제 DDL에는 명시적 인덱스가 6개 있다(기본키·고유키가 만드는 내부 인덱스는 별도).

| 인덱스 이름 | 검색 키 | 연결 업무 |
|---|---|---|
| sessions_expiry | expires_at | 만료 세션 정리 |
| chats_user_time | user_id, created_at, id | 사용자 상담 시간 순서 조회 |
| store_chat_scope | store_id, chat_id | 매장별 상담 연결 |
| store_requests_shop | store_id, id | 점주 자기 매장 요청 |
| store_requests_user | user_id, id | 고객 자기 요청 |
| member_one_pending | user_id WHERE state='pending' (UNIQUE) | 중복 대기 신청 제한 |

[DDL](../../src/backend/chatbot/store.py#L6-L111) · [상담 조회](../../src/backend/chatbot/store.py#L137-L147) · [요청 조회](../../src/backend/chatbot/business.py#L236-L274). 인덱스 추가는 조회가 빨라질 가능성이 있지만 쓰기·공간 비용이 생긴다. 성능 개선은 실제 데이터 분포에서 쿼리 실행 계획(EXPLAIN QUERY PLAN), 응답 시간, 쓰기 비용을 측정한 뒤 결정한다. 인덱스별 운영 실행 계획 측정은 아직 없다. V2는 요청 전체 부하 결과이지 개별 인덱스 효과가 아니며 V4가 명시적 인덱스 수를 확인한다. S07.

## 21. 대규모 트래픽 및 확장성

**발표 핵심:** 사용자 증가를 처리할 수 있는지는 테이블 개수보다 요청 경로, 동시 쓰기, 데이터 규모, 외부 AI 지연, 서비스 자원에 달려 있다. 현재 검증한 범위만 제시한다.

| 동시 사용자 | 요청 수 | 변경 전 p95(ms) | 변경 후 p95(ms) | 변경 후 요청/초 |
|---:|---:|---:|---:|---:|
| 1 | 7 | 18.88 | 22.46 | 174.82 |
| 10 | 70 | 131.43 | 217.51 | 228.63 |
| 25 | 175 | 447.91 | 614.99 | 165.72 |
| 50 | 350 | 969.88 | 873.93 | 231.53 |

p95는 요청의 95%가 그 시간 이내에 끝났다는 지표이다. 위는 ASGITransport(앱 내부 전송), 모의 AI, 임시 DB를 사용한 단계별 합성 부하, 총 602건 및 고유 상담/제출 258쌍이다. 실제 로그인 해시 비용·네트워크·외부 AI·대규모 운영 데이터는 제외되었다. 변경 후 일부 단계의 지연이 증가했으므로 전반적인 성능 향상이나 운영 최대 처리량이라고 말하지 않는다.

향후 단계: (1) 운영 지표·느린 쿼리·오류율·DB 크기 확인 (2) 페이지 단위 조회·쿼리/인덱스 조정 및 필요한 캐시 검토 (3) 별도 시험 환경에서 SQLite 쓰기 병목과 외부 AI 제한 검증 (4) PostgreSQL 후보 환경으로 복제 데이터 이전·API 계약 및 동시성 회귀 비교 (5) 공유 중복 방지, 멱등키(같은 요청의 결과 재사용), 다중 인스턴스·작업 큐를 검증한 뒤 승인 전환. 기준 목표 지연·처리량은 운영 요구에 따라 합의해야 한다.

[부하 원본 증거](../evidence/b71-kp-release-20261216.md) · [변경 후 JSON](../evidence/b71-kp-load-after-20261216.json) · [시험 코드](../../scripts/b71_isolated_load.py). V2. S07·S08.

## 22. 데이터 생명주기 관리

**발표 핵심:** 데이터는 생성부터 이용, 변경, 보존, 만료·삭제까지 업무에 맞는 기준이 필요하다. 구현된 동작과 향후 보존 정책을 구분한다.

| 데이터 | 현재 수명 주기 | 향후 정책 과제 |
|---|---|---|
| 계정·회원 | 가입 생성, 승인·정지·역할 변경, 감사 기록 | 탈퇴·보존기간·삭제 절차 합의 |
| 세션 | 로그인 생성, 활동/절대 만료, 만료 세션 정리, 로그아웃 삭제 | 보안 정책에 따라 만료 설정 검토 |
| 상담·제출 | 성공 시 저장, 본인/공유 범위 조회, 제출 재생 | 사용자 삭제 요청 처리, 보존 기한 및 안전한 연관 삭제 |
| 매장·카탈로그 | 점주 관리, 개정 번호 적용 | 폐점·상품 이력·비공개 전환 기준 |
| 예약·주문 | 신청, 승인/거절, 완료/취소, 당시 스냅샷 보존 | 보존기간·파기·업무 이력 접근 기준 |
| 호출·감사 | 호출 시도 및 회원 행위 기록 | 정책에 맞춘 보존·접근·정기 정리 |
| 백업 | 릴리스별 한 번, 기존 복사본 재사용 | 외부 사본·복구 훈련·보존 기한 |

[Auth.login/logout](../../src/backend/chatbot/auth.py#L42-L80) · [회원 승인과 이력](../../src/backend/chatbot/membership.py#L274-L335) · [상담 저장](../../src/backend/chatbot/store.py#L162-L177) · [백업 처리](../../src/backend/chatbot/release_backup.py#L33-L80). 보존일 수, 법적 의무, 탈퇴 후 자동 파기, 운영 데이터 정기 삭제 및 외부 백업은 현재 입증된 구현으로 표시하지 않는다. 향후 담당자 승인, 백업, 관련 FK 분석, 시험용 데이터에서 안전한 삭제 검증이 필요하다. V1·V3·V5. S07·S08.

## 23. 백업·복구 및 마이그레이션

**발표 핵심:** 이미 서비스 중인 DB를 지우고 새로 만들면 안 된다. 기존 데이터를 복사하고 복구 가능성을 시험한 뒤 추가적인 구조 변경부터 한다.

```mermaid
flowchart TD
    A["시험용 DB 복원·스키마/API 회귀 시험"] --> F{"검증 및 사용자 승인"}
    F -->|아니오| STOP["배포/초기화 중지; 기존 DB 유지"]
    F -->|예| B["병합·수동 배포 시작; 기존 영속 DB 온라인 백업"]
    B --> C{"무결성·FK·공간 검사"}
    C -->|실패| STOP
    C -->|성공| D["기존 DB 보존·추가형 스키마 초기화"]
    D --> G["실서비스 확인 및 실패 시 복구 판단"]
```

위는 향후 변경에 적용할 안전 원칙이다. 실제 PR #39 릴리스는 격리 CI를 먼저 수행한 뒤 배포 시작 시 기존 DB 백업을 생성하고 초기화했다. [실제 시작 순서](../../src/backend/chatbot/app.py#L100-L109), [백업 코드](../../src/backend/chatbot/release_backup.py#L19-L87): SQLite backup API로 읽기 전용 기존 DB를 복사 → integrity_check/FK 검사 → 임시 파일을 원자적으로 게시 → 기존 백업은 덮어쓰지 않는다. 배포에서 기존 18개 테이블을 가진 147,456바이트 사본을 같은 볼륨에 생성한 기록이 있다(V5). 컨테이너 시험에서 재시작 후 데이터 유지 및 시험용 사본 복원 성공(V3). 볼륨 전체 유실 대비 외부 백업·운영 전체 행 대조는 미실행이다.

향후 명칭이나 구조 변경: **추가(Expand)** 조회용 뷰/호환 레이어 생성 → **검증(Migrate)** 테스트 복사본에서 행 수·키·해시·업무 결과 비교 → **전환(Contract)** 기존 의존성이 없는지 확인 후 별도 승인에 따라 기존 구조 정리. DROP, RENAME, 삭제, 운영 데이터 복원은 각각 별도 승인·복구점 확보가 필요하다. PR #40은 읽기 이름 후보일 뿐 물리 이전이 아니다. 기존 정상 버전 복구와 데이터 복원은 서로 다른 조치이며 자동 데이터 복원을 하지 않는다. [릴리스 기록](../evidence/b71-kp-release-20261216.md) · [실서비스 배포 증거](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/pull/39#issuecomment-7740638645). S08·S09.

## 24. 데이터베이스 시험 및 검증

**발표 핵심:** 시험에 합격했다는 표현에는 반드시 시험한 버전, 환경, 범위, 결과가 따라야 한다.

### 검증 증거

| ID | 확인 대상 및 환경 | 실제 결과와 원본 |
|---|---|---|
| V1 | 최종 시험 후보 d86253bd, 제품과 동일 tree cb0a0e49; GitHub Actions 격리 CI | **10/10 작업 성공**, Python 137/137, 하네스(자동 검증 통제) 37/37, 지침 27/27. [전체 CI](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/actions/runs/49578141507) · [Python·브라우저 시험 로그](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/actions/runs/49578141507/job/152661775356) · [동일 tree 기록](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/pull/39#issuecomment-7740638645) |
| V2 | 합성 사용자 1·10·25·50, 임시 SQLite, 모의 AI | **602/602 요청**, 258개 고유 상담·제출 쌍, FK/무결성 오류 없음, 외부 AI 호출 0. [릴리스 부하 기록](../evidence/b71-kp-release-20261216.md) · [변경 전 JSON](../evidence/b71-kp-load-before-20261216.json) · [변경 후 JSON](../evidence/b71-kp-load-after-20261216.json) |
| V3 | CI 격리 컨테이너·시험 데이터 | 비관리자 UID, 가입·로그인·모의 상담, 재시작 후 저장 데이터 유지, 초기화 전 백업·시험용 사본 복원 **PASS**. [컨테이너 로그](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/actions/runs/49578141507/job/152661776017) |
| V4 | 이번 설명서의 스키마 교차 확인; 제품 소스 DDL을 메모리 SQLite에서 재현, 전체 ERD와 FK·필드 검증 | **18 테이블, 22 FK, 6 명시 인덱스**, 승인 목차 25개와 일치. 운영 DB에 접속한 결과가 아니다. [DDL](../../src/backend/chatbot/store.py#L6-L111), [검증 방법](#재현-절차) 및 이 PR의 문서 검증 기록 |
| V5 | 기존 Railway 실서비스 배포 0972cab7-7703-4d5c-8fc7-216712c5235c, 실제 배포 SHA 0b4b8f21 | **SUCCESS**; /, /healthz, /readyz 200; 비인증 /api/me/chats 401; 기존 최고관리자 로그인 200, /api/me 세션 복원 200, 로그아웃 204. 동일 볼륨 백업 147,456 B/18 테이블. [배포 원본](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/pull/39#issuecomment-7740638645) · [실제 인증 원본](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/pull/39#issuecomment-7740820330) |

V1의 대표 시험(그 외 전체 결과는 CI 원본):

| 검증 목적 | 원본 테스트 함수 | 결과 |
|---|---|---|
| 승인 단계·자기 승인 금지 | test_approval_chain_cannot_be_skipped_or_self_approved ([회원 시험](../../tests/test_membership.py)) | ok |
| 동시 승인 중복 방지 | test_concurrent_approval_creates_exactly_one_store_and_audit ([회원 시험](../../tests/test_membership.py)) | ok |
| 기존 데이터 추가형 초기화 | test_additive_initialize_preserves_existing_rows_and_credentials ([세션 시험](../../tests/test_browser_sessions.py)) | ok |
| 로그인/세션 복원 및 탈취 방지 | test_cookie_restores_identity_without_revealing_session_token ([세션 시험](../../tests/test_browser_sessions.py)) | ok |
| 사용자별 상담·문맥 격리 | test_context_history_isolation_and_persistence ([상담 시험](../../tests/test_app.py)) | ok |
| 저장 실패 롤백·재시도 회복 | test_db_write_failure_rolls_back_and_retry_recovers ([상담 시험](../../tests/test_app.py)) | ok |
| AI 호출 한도 경쟁 | test_atomic_reservation ([AI 한도 시험](../../tests/test_live_guard.py)) | ok |
| 카탈로그 수정 충돌·공개 정보 | test_catalog_revision_scope_and_public_filter ([업무 시험](../../tests/test_business.py)) | ok |
| 주문 가격·재생·상태 격리 | test_order_price_idempotency_and_state_isolation ([업무 시험](../../tests/test_business.py)) | ok |

### 재현 절차

평가자는 저장소의 기준 제품 소스를 확보한 **시험 환경**에서 다음 Python 명령으로 운영 데이터 없이 DDL의 숫자를 확인할 수 있다. 저장소 루트에서 실행한다. 실제 서비스 주소나 비밀 키는 불필요하다.

```bash
python - <<'PY'
import ast, sqlite3
from pathlib import Path
source = ast.parse(Path("src/backend/chatbot/store.py").read_text())
schema = next(ast.literal_eval(n.value) for n in source.body
              if isinstance(n, ast.Assign) and any(
                  isinstance(t, ast.Name) and t.id == "SCHEMA" for t in n.targets))
with sqlite3.connect(":memory:") as db:
    db.execute("PRAGMA foreign_keys=ON")
    db.executescript(schema)
    tables = [r[0] for r in db.execute(
        "SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%'")]
    fk_count = sum(len(db.execute(f'PRAGMA foreign_key_list("{t}")').fetchall())
                   for t in tables)
    index_count = db.execute(
        "SELECT COUNT(*) FROM sqlite_master WHERE type='index' AND sql IS NOT NULL"
    ).fetchone()[0]
    print(len(tables), fk_count, index_count)
    assert (len(tables), fk_count, index_count) == (18, 22, 6)
    assert db.execute("PRAGMA integrity_check").fetchone() == ("ok",)
    assert db.execute("PRAGMA foreign_key_check").fetchall() == []
PY
```

기대 출력: `18 22 6`. 빈 메모리 DB 검사이므로 기존 운영 데이터 무결성 전수 검사와 다르다. 브라우저·컨테이너·회귀 시험은 [CI 워크플로](../../.github/workflows/b71-kp-acceptance.yml)의 환경과 시험 명령을 따른다.

**확인하지 않은 항목:** 이번 문서 작성은 제품 CI 신규 실행이나 실제 데이터 조회·배포가 아니다. 기존 제품 릴리스의 Codex Cloud 독립 검증은 사용자의 1회 예외 승인으로 WAIVED_BY_USER이며 PASS가 아니다. 신규 독립 검증, 신규 실제 외부 AI 답변, 고객·점주·시스템 관리자 배포 후 실로그인, 운영 전체 행 전수 비교, 대규모 운영 최대 처리량, 외부 백업, 실발표/공식 평가 결과는 확인하지 않았다. 평가자는 [공식 평가](../evaluation/criteria.md) 원문과 구분하여 질문한다. S09.

## 25. 설계 성과 및 향후 개선 방향

**발표 핵심:** 현재 제품은 18개 테이블의 역할과 4종 사용자 업무, API, 실제 코드 및 검증 증거가 연결되어 있다. 설계를 쉽게 설명할 수 있는 상태를 유지하되 미검증 확장성과 운영 보호 사항은 개선 과제로 남긴다.

| 우선순위 | 개선 방향 | 완료 판정 기준 |
|---|---|---|
| 1 | 문서·명칭 관리: 실제 스키마와 평가 자료의 동기화, 읽기용 연관 이름 | 18개 관계 검증, 조회 뷰 후보는 제품 승인·회귀 후 적용 |
| 2 | 보안·책임 관리: 핵심 함수의 업무 이유와 접근 범위 주석, 감사·보존 기준 | 실제 함수·시험·문서 추적 일치, 보존 규칙 승인 |
| 3 | 검색·동시성: 실행 계획, 페이지 조회, 실제 요구 부하의 격리 시험 | 지연·오류·정합성 기준 합의 및 측정 |
| 4 | 복구·확장: 외부 백업·복원 훈련, 필요 시 PostgreSQL 이전 | 복사 데이터 행·관계 대조, API 회귀, 명시적 전환/복구 승인 |
| 5 | 발표: S01~S09에서 핵심 ERD 및 시험 결과 설명 | 발표자 실제 리허설, 평가 질문별 근거 확인 |

기존 정상 기능·데이터를 보존하며 물리 테이블 강제 감축, 직접 운영 DDL 변경, 자동 배포 활성화를 하지 않는다. 코드와 데이터 사전을 한 번에 변경하고, 각 단계에서 기존 기능 시험 및 데이터 무결성을 재확인한다. [통합 설계 표준](../engineering-design-standard.md) · [단계별 개선 계획](../engineering-improvement-plan.md) · [발표 안내](README.md) · [공식 평가](../evaluation/criteria.md). V1~V5 및 각각의 한계를 근거로 설명한다.

**마무리 답변 예시:** “저희 서비스는 사용자 중심으로 상담, 회원 승인, 매장, 예약·주문의 책임을 명확히 나눴습니다. SQLite를 사용한 현재 구조는 18개 테이블과 22개 외래키로 구성됩니다. 운영 데이터 보존을 고려하여 기존 테이블을 유지하고 이름과 문서부터 개선합니다. 동일 제품의 기존 자동 시험 137개, 격리 부하 시험, 배포 및 최고관리자 인증 근거를 제시할 수 있습니다. 다만 실제 대규모 트래픽, 외부 AI와 외부 백업은 별도 검증이 필요합니다.”

**평가 데모 순서 제안(실제 발표 아님):** S01 서비스 목적 → S03 전체 ERD와 명명 → S04 가입·승인 및 로그인 → S05 매장·서비스 요청 → S06 AI 상담·호출 → S07 보안·성능 → S08 데이터 유지 → S09 시험·개선. 상세 필드/소스 링크는 질문을 받을 때 열고, 운영 계정이나 개인정보를 노출하지 않는다.
