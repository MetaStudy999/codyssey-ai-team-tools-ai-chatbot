# 미션 B7-1 백엔드 입문자용 개발 표준 및 개선 안내 (BP01~BP10)

기준 제품: [0b4b8f21](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/commit/0b4b8f21f913eaa47f78d937f65823e8d57fda25).
이 문서는 개선 후보의 실제 코드와 연결한다. 제품 병합·운영 DB 변경·배포는 포함하지 않는다.

## 1. 처음 코드를 읽는 순서 (BP01~BP04)

1. [통합 설계 표준](../engineering-design-standard.md)과 [업무 용어](glossary.md)로 목적을 이해한다.
2. [데이터 사전 및 ERD](database.md)에서 저장되는 정보와 관계를 확인한다.
3. 아래 표에서 업무 API와 담당 모듈을 찾고, 함수의 한글 설명과 처리 순서를 읽는다.
4. 시험에서 정상·거절·중복·장애 사례를 확인한다. 내부 동작만 개선하고 공개 API 이름·필드와 SQL 스키마는 유지한다.

**명명 규칙:** Python 변수·함수는 `snake_case`, 클래스는 `PascalCase`, 상수는 `UPPER_CASE`. 객체의 역할을 이름에 담고, `user_id`, `store_id`, `application_id`, `service_request_id`처럼 같은 업무 개념을 동일한 이름으로 표현한다. 공개 계약인 `sid`, `rid`, `uid` 경로 매개변수는 변경하지 않는다. 이미 사용 중인 함수·클래스·DB 테이블 이름은 호환성 우선으로 유지한다.

**설명 규칙:** 모듈 상단에는 한글로 책임을, 일반 함수의 문서 문자열(docstring)에는 입력·역할·결과와 핵심 조건을 적는다. API 처리 함수의 설명은 OpenAPI 자동 생성 계약을 변경하지 않도록 일반 주석을 사용한다. 자명한 대입 대신 권한 판단, 중복 방지, 트랜잭션, 장애 복구의 이유를 설명한다. 주석과 코드가 모순되면 코드를 확인하고 설명을 갱신한다.

**SQL 규칙:** 읽기(SELECT), 생성(INSERT), 수정(UPDATE), 삭제(DELETE)의 목적을 명확히 하고 긴 문장은 절 단위로 읽게 배치한다. 질의 값은 `?` 매개변수로 바인딩한다. 기존 SQL 의미·조건·테이블·컬럼과 인덱스는 보존한다. 여러 테이블을 함께 변경하는 승인·상담·예약 작업은 기존 트랜잭션 경계를 유지한다.

| 기존 내부 변수 | 개선 내부 변수 | 의미 |
|---|---|---|
| `uid` | `user_id` | 요청자의 사용자 ID |
| `me` | `current_member` | 현재 인증된 회원 |
| `desired` | `decision_state` | 승인/거절 결과 상태 |
| `saved` | `saved_chat` | 기존에 저장된 상담 |
| `reserved` | `call_reserved` | AI 호출 한도 확보 여부 |
| `raw` | `request_payload_json` | 예약·주문 원본 요청 JSON |
| `rid` (내부 생성 ID) | `service_request_id` | 생성된 매장 서비스 요청 ID |
| `expires` | `idle_expires_at` | 활동 없는 세션의 만료 시각 |

## 2. 실제 소스 읽기 지도 (BP05~BP09)

| 업무 | 실제 모듈 및 주요 함수 | DB 테이블(영문 실제 이름) | 대표 API / 시험 |
|---|---|---|---|
| 인증·로그인 | [auth.py](../../src/backend/chatbot/auth.py) `Auth.register/login/require_user/logout` | users, credentials, sessions, member_accounts | POST /api/auth/login · [test_app](../../tests/test_app.py) |
| 브라우저 세션 | [browser_sessions.py](../../src/backend/chatbot/browser_sessions.py) `login_browser/browser_session` | sessions, browser_sessions | [실제 API 명세와 시험](../../tests/test_browser_sessions.py) |
| 회원 가입·승인 | [membership.py](../../src/backend/chatbot/membership.py) `apply_signup/can_decide/decide/approve_member_application/reject_member_application` | users, credentials, member_accounts, member_requests, member_audit, stores | POST /api/member-requests/{rid}/decision · [test_membership](../../tests/test_membership.py) |
| 상담 | [app.py](../../src/backend/chatbot/app.py) `chat/load_chat/save_chat`, [provider.py](../../src/backend/chatbot/provider.py) | chats, chat_submissions, store_chat_context, ai_access, live_call_reservations, ai_admin_limit | POST /api/chat · [test_app](../../tests/test_app.py), [test_live_transport](../../tests/test_live_transport.py) |
| 상담 저장 | [store.py](../../src/backend/chatbot/store.py) `ChatStore.save/find_submission/list_for_user/reserve_live_call` | chats, chat_submissions, store_chat_context, live_call_reservations | GET /api/me/chats · [test_knowledge_improvements](../../tests/test_knowledge_improvements.py) |
| 매장 | [shops.py](../../src/backend/chatbot/shops.py) `shop_for_owner/register_shop_routes` | stores, member_accounts | [test_store_access](../../tests/test_store_access.py) |
| 상품·예약·주문 | [business.py](../../src/backend/chatbot/business.py) `create_request/can_transition_owner_request/transition_request` | store_catalogs, store_requests, stores | [test_business](../../tests/test_business.py) |
| 관리자 | [admin_overview.py](../../src/backend/chatbot/admin_overview.py), [membership_admin.py](../../src/backend/chatbot/membership_admin.py) | member_accounts, member_requests, member_audit, ai_access, admin_owner, ai_admin_limit | [test_admin_overview](../../tests/test_admin_overview.py), [test_account_admin](../../tests/test_account_admin.py) |
| 운영 설정·백업·API 명세 | [settings.py](../../src/backend/chatbot/settings.py), [release_backup.py](../../src/backend/chatbot/release_backup.py), [api_catalog.py](../../src/backend/chatbot/api_catalog.py) | 스키마 전체 및 설정 | [test_release_backup](../../tests/test_release_backup.py), [test_api_catalog](../../tests/test_api_catalog.py) |

### 회원 승인: 전체 흐름을 먼저 읽기

```mermaid
flowchart TD
    R[승인 또는 거절 요청] --> A[인증·승인 담당자 권한 확인]
    A --> B{신청 승인 대기 중?}
    B -->|이미 동일하게 처리| E[기존 결과 반환]
    B -->|다른 결정| F[409 충돌]
    B -->|대기 상태| C{승인 또는 거절}
    C -->|승인| D[approve_member_application: 회원 역할·소속 반영]
    C -->|거절| J[reject_member_application: 사유 확인·대기 계정 거절]
    D --> G[신청 결정·감사 이력 저장]
    J --> G
    G --> H[같은 트랜잭션 완료]
```

권한 없는 경우, 정지 계정 등의 오류 처리는 기존대로 유지한다. 두 내부 함수를 분리했지만 각각 자체 커밋하지 않는다. 기존 승인 처리의 SQL 실행 및 업무 판단 순서를 유지한다.

### 상담: 외부 AI와 DB의 책임

`chat` 인증 → `load_chat` 매장 범위/저장 제출 확인 → 필요 시 `reserve_live_call` → AI 제공자 호출 → `save_chat` 재인증·저장 → 진행 상태 해제. AI 호출이 기다리는 동안 DB 트랜잭션을 열어 두지 않는다. 중복 제출은 저장한 응답을 재사용한다.

### 권한과 주문

`Auth.require_user`는 잠금·만료·미승인 여부를 기존 정책대로 확인하고, 브라우저 세션은 활동 만료와 절대 만료를 별도로 유지한다. 예약 시간, 주문 가능 메뉴 및 가격을 재확인한 뒤 당시 정보를 저장한다. 이미 처리한 요청 키에 다른 내용을 보내면 충돌로 처리한다.

## 3. 평가 설명 및 발표 연결 (BP09)

- [기존 업무 흐름](code-flow.md), [추적표](traceability.yaml), [발표 자료 목차](../presentation/README.md): 평가 ID/슬라이드 ID는 기존 연결을 재사용한다.
- [상세 ERD 평가 설명서 — 별도 문서 후보](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/docs/b71-erd-evaluation-outline-20261216/docs/presentation/erd-evaluation-guide.md): 한글 테이블명·컬럼 설명과 코드 책임을 대조한다. 별도 문서 PR의 내용을 이 제품 후보에 병합한 것은 아니다.
- [호환성 회귀 시험](../../tests/test_backend_readability_contract.py), [실행 증거](../../harness/records/B71-BP-20261216.md): 변경 전/후 API 및 DB의 동일성, 시험 환경, 미검증 범위를 확인한다.
- 발표에서는 업무 목적 → ERD 관계 → 함수 → API → 정상/거절/중복 시험 → 실제 증거 순으로 설명한다. 운영 데이터의 실측이나 생산 부하 결과로 합성 시험을 표현하지 않는다.

## 4. 재현과 변경 통제 (BP10)

격리된 시험 환경에서 저장소 루트 기준:

```sh
python -m unittest discover -s tests -v
python -m scripts.b71_isolated_load
node harness/validate.cjs
node --test harness/validate.test.cjs
python scripts/check_instruction_policy.py
```

전체 회귀 시험은 고정 의존성 및 Chromium 설치가 필요한 CI(지속적 통합)에서 수행한다. 합성 DB 시험에서 실사용 AI 또는 운영 DB에 연결하지 않는다. 본 개선 이후에도 API 경로 및 메서드·파라미터, 스키마 검증을 통과해야 한다. 독립 검토와 병합 승인·수동 배포·실제 서비스 검증은 별도 단계이다.
