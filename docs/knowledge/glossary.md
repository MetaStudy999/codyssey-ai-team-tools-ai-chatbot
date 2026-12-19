# B7-1 공통 업무 용어 및 명명 기준 V1.0.0

- 기준일: 2026-12-15 (KST), 기준 제품 [c6ea5984](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/commit/c6ea5984cf9f3cf745ee91aeef333926461d3230).
- [지식 탐색](README.md) · [통합 설계 표준](../engineering-design-standard.md).
- 현재 제품 용어의 역할을 설명하고 더 명확한 후보 용어를 제시한다. 물리 테이블·API·함수명은 변경하지 않았다. 전체 필드의 데이터 사전·ERD는 개선 계획 KP04에서 작성·검증한다.

## 1. 업무 개념

| 한국어 업무 용어 | 영어·코드 표현 | 의미 및 구분 |
|---|---|---|
| 사용자 계정 | User Account | 로그인 식별 대상. 회원의 현재 역할·상태와 별개 개념 |
| 인증 | Authentication | 사용자가 누구인지 확인. 인가와 구별 |
| 인가 | Authorization | 해당 사용자가 특정 자원 및 업무에 접근 가능한지 검증 |
| 회원 프로필 | Membership Profile | 계정의 회원 역할·승인 상태·매장 소속·표시 이름 |
| 회원 신청 | Membership Application | 가입 또는 역할/매장 변경을 요청하는 승인 대상 |
| 신청 처리자 | Approver / Decision Actor | 해당 신청을 승인 또는 거절할 권한을 가진 사람 |
| AI 사용 허용 | AI User Permission | 실제 AI 호출 허용 여부. 회원 가입 승인과 독립 |
| AI 호출 한도 | AI Call Limit | 환경의 최대값과 관리 설정을 고려한 전체 한도 |
| AI 호출 시도 | AI Call Attempt | 외부 호출 전 한도를 확보한 시도. 성공 응답·실제 청구와 구별 |
| 상담 요청·제출 | Chat Request / Submission | 질문 처리의 시작 단위 및 중복 식별. 저장 결과와 구별 |
| 상담 문답 | Chat Exchange | 저장 완료된 질문과 답변 한 쌍 |
| 매장 상담 공유 | Store Chat Share | 명시적으로 선택한 매장과 상담 관계. 개인 상담과 구별 |
| 매장 카탈로그 | Store Catalog | 메뉴·FAQ·영업 정보 등 공개 매장 자료의 개정 정보 |
| 서비스 요청 | Store Service Request | 내부 예약·주문 요청. 외부 예약 확정·결제·배송이 아님 |
| 요청 상태 | Request Status / State | 업무 허용 전이와 각 역할의 권한에 따른 상태 |
| 스냅샷 | Snapshot | 주문 당시 가격·수량 등 시간이 지나도 보존해야 하는 기록 |
| 감사 이력 | Audit Event | 변경 행위자·대상·사유·이전/이후 정보 및 추적 식별자 |
| 세션 | Session | 만료 가능한 로그인 상태. 브라우저 추가 세션 정책과 API 방식 구별 |
| 레거시 호환 | Legacy Compatibility | 기존 등록·권한·데이터를 보존하는 이전 경로; 확인 없이 제거하지 않음 |

## 2. 식별자 구분

| 표현 | 의미 |
|---|---|
| user_id | 계정의 고유 식별값 |
| store_id | 매장 식별값 |
| application_id | 회원 신청 식별값(현재 member_requests.id) |
| chat_id | 저장된 채팅 문답 식별값 |
| submission_id | 사용자별 채팅 제출 중복 방지 식별값; 현행 저장 완료 후 연결 |
| service_request_id | 내부 주문·예약 식별값(현재 store_requests.id) |
| request_key | 사용자별 매장 서비스 요청 중복 방지 키 |
| request_id | HTTP 처리·로그 상관관계 ID. 회원 감사의 request_id는 신청 ID와 다름 |
| revision | 동시 변경 충돌 등을 확인하기 위한 개정 번호 |
| token_hash | 인증 토큰 해시. 원문 토큰을 기록하는 필드가 아님 |

## 3. 현행 18개 테이블과 업무 역할

[실제 DDL](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/c6ea5984cf9f3cf745ee91aeef333926461d3230/chatbot/store.py), [구조화 업무 관계](traceability.yaml)를 기준으로 한다. 통합 후보는 표준 §6의 검증 조건을 모두 충족해야 하며, 이름이 유사하다는 이유로 합치지 않는다.

| 현재 테이블 | 자기 설명적 후보 | 업무 책임 |
|---|---|---|
| users | user_accounts | 로그인 계정 식별 |
| credentials | user_credentials (읽기 뷰) | 비밀번호 검증 자료 |
| sessions | user_sessions (읽기 뷰) | 인증 세션·만료 |
| browser_sessions | auth_browser_sessions | 브라우저 세션 최대/활동 시각 |
| chats | chat_messages (읽기 뷰; 질문·답변 쌍) | 저장된 질문·답변 |
| admin_owner | legacy_admin_assignments | 이전 관리자 지정 정보 |
| ai_access | ai_user_permissions (읽기 뷰) | 실제 AI 사용 허용 |
| ai_admin_limit | ai_call_limit_settings | 전체 실제 호출 관리 한도 |
| live_call_reservations | ai_call_reservations (읽기 뷰) | 외부 AI 호출 전 확보한 시도 |
| stores | stores | 매장 및 소유자 |
| store_catalogs | store_catalogs | 개정 번호·공개 자료(JSON) |
| store_chat_context | chat_store_shares | 저장된 문답과 공유 매장 관계 |
| store_requests | store_service_requests (읽기 뷰) | 예약·주문 유형·상태·요청·스냅샷 |
| chat_submissions | chat_requests (처리 모델 개선 후보) | 사용자별 제출 ID와 저장 완료 채팅 연결 |
| member_settings | membership_settings | 회원 정책 활성화·시연 관련 설정 |
| member_accounts | user_access_profiles | 회원 역할·상태·매장 소속 및 변경 통제 |
| member_requests | membership_requests (읽기 뷰) | 회원 신청 및 결정 |
| member_audit | membership_audit_logs (읽기 뷰) | 회원 변경 감사 기록 |

## 4. 명명 적용 규칙

- 테이블은 업무 중심 복수 명사, 필드와 함수는 소문자 밑줄(snake_case), 클래스/자료형은 업무 명사(PascalCase)를 기본으로 한다. 현재 JavaScript 형식의 일관성을 보존하고 의미 중심 이름을 사용한다.
- 함수명은 동사와 업무 대상을 조합하고 조회(get/list), 검증(validate/ensure), 권한 판정(can/is), 상태 변경(process/change), 이력 기록(record), 저장(save), 생성(create)을 구분한다.
- 반환 결과가 true/false인지 결과 개체인지 또는 실패 상태인지 명확히 한다. 예를 들어 현재 reserve_live_call은 허용되지 않음(None), 한도 소진(False), 확보 성공(True)의 세 가지 결과가 가능하므로 이름 및 반환 계약을 보완하고 모든 호출자의 분기 및 기존 한도 정책을 검증한다.
- 권한·역할·상태는 단일 공통 용어를 사용하며 DB CHECK, API 스키마, 코드, 화면·문서의 실제 계약을 동기화한다. 승인/거절과 이용 정지/복구, 주문의 접수/수락/완료/취소는 동일하지 않다.
- 현재 이름 그대로도 역할이 명확하고 변경 비용이 불필요하게 크다면 유지한다. 변경은 호환 경로와 기존 데이터·API 보호 조건을 만족할 때만 적용한다.

2026-12-16 보완: 사용자 요청의 최신 8개 명칭을 [읽기 전용 DB 뷰 개선](database-naming.md) 후보로 구현했다. 표의 “읽기 뷰” 표시가 아닌 이름은 기존 제안이며 구현하지 않았다. 물리 테이블·업무 SQL·API 및 운영 DB는 변경하지 않았다.
