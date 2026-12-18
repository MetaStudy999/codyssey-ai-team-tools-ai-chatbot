# 미션 7-1 백엔드 파일별 역할 지도

이 문서는 **앱 모듈 분리 개선 후보**의 코드 구조를 설명합니다. 배포 완료를 의미하지 않습니다. 기존 평가 근거의 고정 커밋 링크와 15장 교안 원문은 보존합니다.

## 1. 실행 시작 파일

[app.py](../src/backend/chatbot/app.py)는 서버 조립 파일입니다. 사용 환경 설정을 읽고, 앱을 생성하며, 역할별 모듈을 기존 순서대로 등록합니다. 실행 진입점 `chatbot.app:create_app`은 유지됩니다.

- 분리 전: 916줄.
- 분리 후: 51줄.
- 기존 실행 함수·클래스 46개를 분리 파일로 이동했으며 실행 구문 트리(AST)가 모두 동일합니다.
- 기존 API 35개 명세 경로, SQLite 스키마, 권한 및 호출 한도를 변경하지 않았습니다.
- 전체 코드 줄 수는 새 모듈의 가져오기와 역할 설명 때문에 늘어날 수 있습니다. 목적은 코드 삭제가 아닌 역할별 분리입니다.

## 2. 어떤 파일을 읽으면 될까요?

| 파일 | 주요 역할 | 연결 함수 |
|---|---|---|
| [app.py](../src/backend/chatbot/app.py) | 서버 설정과 기능 연결 | `create_app` |
| [app_lifespan.py](../src/backend/chatbot/app_lifespan.py) | 앱 시작·종료, DB 준비, AI 클라이언트 설정 | `build_lifespan` |
| [http_support.py](../src/backend/chatbot/http_support.py) | 토큰 추출·공통 오류·요청 추적 로그 | `session_token`, `error`, `event` |
| [http_middleware.py](../src/backend/chatbot/http_middleware.py) | 세션, 보안 헤더, 요청 위조 검증, 공통 오류 | `register_http_middleware` |
| [web_routes.py](../src/backend/chatbot/web_routes.py) | 정적 웹 화면 제공, 서버 상태 확인 | `register_web_routes` |
| [schemas.py](../src/backend/chatbot/schemas.py) | 로그인·질문·관리자 요청 형식 | `Credentials`, `Question`, `AdminClaim`, `Approval`, `Limit` |
| [auth_routes.py](../src/backend/chatbot/auth_routes.py) | 회원가입·로그인·세션·내 계정 API | `register_auth_routes` |
| [admin_routes.py](../src/backend/chatbot/admin_routes.py) | 최초 관리자 등록·사용자 목록·AI 승인·한도 | `register_admin_routes` |
| [chat_routes.py](../src/backend/chatbot/chat_routes.py) | 질문 제출·AI/자동 응답·대화 기록·저장 | `register_chat_routes` |

기존 서비스 파일도 그대로 사용합니다.

| 기존 파일 | 역할 |
|---|---|
| [auth.py](../src/backend/chatbot/auth.py), [browser_sessions.py](../src/backend/chatbot/browser_sessions.py) | 인증, 비밀번호 및 세션 처리 |
| [provider.py](../src/backend/chatbot/provider.py) | 실제 AI/모의 AI 전송과 자동 안내 |
| [store.py](../src/backend/chatbot/store.py), [repositories.py](../src/backend/chatbot/repositories.py) | SQLite 스키마·저장·질의 |
| [membership.py](../src/backend/chatbot/membership.py), [membership_admin.py](../src/backend/chatbot/membership_admin.py) | 회원 승인 및 관리자 초기화 |
| [shops.py](../src/backend/chatbot/shops.py), [business.py](../src/backend/chatbot/business.py) | 매장 관리, 메뉴, 예약·주문 |
| [admin_overview.py](../src/backend/chatbot/admin_overview.py), [api_catalog.py](../src/backend/chatbot/api_catalog.py) | 관리자 대시보드 및 API 목록 |
| [settings.py](../src/backend/chatbot/settings.py), [release_backup.py](../src/backend/chatbot/release_backup.py) | 환경 설정 및 DB 백업 |

## 3. 흐름도

```mermaid
flowchart TD
  Start[app.py 서버 조립] --> MW[http_middleware.py 공통 보안]
  MW --> Web[web_routes.py 화면·상태]
  MW --> Auth[auth_routes.py 회원·인증]
  MW --> Admin[admin_routes.py 관리자]
  MW --> Chat[chat_routes.py 상담]
  Auth --> DB[store.py / repositories.py]
  Admin --> DB
  Chat --> AI[provider.py AI 또는 자동 안내]
  AI --> Chat
  Chat --> DB
  Chat --> Result[응답 반환]
```

질문 제출 시에는 `http_middleware.py`에서 보안 검사와 요청 추적을 한 뒤, `chat_routes.py`의 `chat()`이 사용자 인증, 매장 범위, 중복 제출과 호출 한도를 검사합니다. `provider.py`가 답변을 생성하며, `chat_routes.py`에서 권한을 재검증한 후 `store.py`를 이용하여 저장합니다. 사용자에게 반환되는 응답 형식은 그대로입니다.

## 4. 검증

[개선 기록](../harness/records/B71-APP-SPLIT-20261218.md)과 [계약 및 구조 시험](../tests/test_evaluation_repository_boundaries.py)을 확인합니다. 기존 PR #49의 PEP 8 후보와 새 분리 후보의 독립 검증을 각각 확인하며, 운영 데이터·배포는 변경하지 않습니다.

## 5. 관리자 읽기 전용 검색 통합 후보

PR #50을 별도 통합 후보에서 연결합니다. 기존 분리 후보 #51의 51줄은 고정 이력입니다. 이 통합 후보의 app.py는 53줄로, 검색 모듈 import 및 등록 2줄을 추가합니다.

| 파일 | 역할 | 연결 함수 |
|---|---|---|
| [admin_search.py](../src/backend/chatbot/admin_search.py) | 관리자 전용 읽기 전용 고정 SQL 검색과 HTML 화면 | `register_admin_search(app, path, settings, session_token, error)` |

공개 OpenAPI는 변경하지 않고 내부 검색 경로 2개와 스타일 경로 1개를 추가합니다. `http_middleware.py`는 검색 요청에서 세션 만료 시간을 갱신하지 않는 PR #50 규칙을 유지합니다. 고정 후보 및 기존 검증 근거는 변경하지 않습니다. 통합 검증 및 독립 인수 후에만 main 병합합니다.

## 6. 관리자 직접 SQL 편집기 (PR #53 통합 후보)

| 파일 | 역할 | 연결 함수 |
|---|---|---|
| [admin_sql.py](../src/backend/chatbot/admin_sql.py) | 최고관리자 전용 SQL 입력 및 제한된 읽기 전용 실행 | `register_admin_sql`, `query_snapshot`, `editor_authorizer` |

기존 10개 상황별 검색 화면에서 SQL 편집기로 이동한다. 최고관리자만 허용된 14개 테이블과 필드를 조회하며, 최대 100행·24열·2초 실행 제한을 적용한다. 기존 공개 API 및 데이터베이스 구조를 유지하며 내부 편집기·실행·정적 파일 경로 4개를 추가한다. 운영 배포 전 독립 검증 및 별도 승인 필요.
