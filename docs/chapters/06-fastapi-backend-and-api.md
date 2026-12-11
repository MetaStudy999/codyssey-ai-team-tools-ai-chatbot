# B7-1 제6장. FastAPI 백엔드와 API 구현

> 교안 V1.0 · 공식 원문 4.1~4.5 및 6.1~6.2 기반. 실제 FastAPI TestClient 독립 시험 9/9 PASS. 외부 AI 연동과 최종 웹 서비스는 미검증.

[제5장](05-authentication-and-access-control.md) · [공식 원문](../mission.md) · [실습](../labs/06-fastapi-backend-and-api.md)

## 학습 목표

- HTTP 라우팅, 요청 모델, 입력 검증을 설명한다.
- 실제 FastAPI 라우트와 인증·DB를 연결한다.
- 오류 상태 코드 및 안전한 로그를 구분한다.
- API 명세와 시험 결과를 평가에 활용한다.

## 6.1 라우팅·요청/응답 모델·입력 검증

FastAPI는 URL과 HTTP 메서드를 Python 함수에 연결하는 웹 프레임워크다. Pydantic 모델은 입력 형식과 길이를 검증한다. 본 예제에서는 질문 길이 1~2000자, 사용자명 1~64자, 비밀번호 모델 상한 128자를 설계값으로 정했다. 제5장 가입 정책은 12~128자를 별도로 검사한다. 공백 질문을 추가 거부하고 extra='forbid'로 정의되지 않은 user_id 등 추가 필드를 차단한다. 입력 제한은 공식 원문의 고정값이 아니라 예제 선택이다.

검증 오류 응답은 INVALID_INPUT으로 통일하여 비밀번호나 입력값을 그대로 반환하지 않는다. 클라이언트 입력을 HTML로 표시할 때에는 출력 인코딩 등 별도 XSS 대응도 필요하다. 이 장에서 모든 웹 공격 방어를 완료한 것은 아니다.

## 6.2 챗봇 및 대화 조회 API와 상태 코드

| 메서드·주소 | 권한 | 정상 응답 |
|---|---|---|
| POST /api/auth/register | 공개 | 201, user_id |
| POST /api/auth/login | 공개 | 200, access_token 및 token_type |
| POST /api/chat | 로그인 | 200, answer/chat_id/request_id |
| GET /api/me/chats | 로그인 | 200, 본인 대화 배열 |

Authorization 헤더의 Bearer 토큰을 서버에서 검증하고 실제 사용자 ID로 저장/조회한다. 사용자가 보낸 임의 ID는 사용하지 않는다. 인증 실패 401, 가입 중복 409, 유효하지 않은 입력 422, 시험용 제공자 실패 502, DB 오류 503, TimeoutError 504를 사용한다. 상태 코드는 본 예제 계약이다. 실제 HTTP 쿠키 방식과 웹 UI는 이후 설계 및 검증한다.

```mermaid
flowchart LR
 U[클라이언트] --> R[FastAPI 라우트]
 R --> A[Auth: 사용자 확인]
 A --> S[ChatStore: 본인 데이터]
 R --> P[주입된 응답 제공 함수]
 P --> S
 R --> L[요청 ID와 이벤트 로그]
```

## 6.3 핵심 함수와 모듈 책임·예외 처리

api_app은 HTTP 경계, auth는 비밀번호·세션, chat_store는 데이터 저장, provider는 응답 제공의 책임을 맡는다. 의존성 주입(Dependency Injection)은 응답 함수를 외부에서 전달하여 실제 API 없이도 정상·실패 시험을 가능하게 한다. 동기 라우트마다 별도 SQLite 연결을 열고 닫아 다른 스레드의 연결을 재사용하지 않는다. 예제에서는 연결마다 스키마를 확인하는 단순 방식을 유지한다. 실제 운영에서는 초기화/마이그레이션 분리, 연결 관리, DB 경합, 인증 속도 제한 등을 보완해야 한다.

로그 이벤트는 요청 ID를 기준으로 request_received, ai_call_start, ai_call_success/failure, db_save_success/failure를 연결한다. 실제 비밀번호·토큰·질문·내부 오류 내용을 노출하지 않는다. DB 저장 성공 이후에 응답한다. 본 시험은 TimeoutError 발생 시 오류 변환을 검증한다. 외부 HTTP 타임아웃 자체는 제7~8장에서 실제 설정 및 시험해야 한다. INFO 로그를 보려면 학습 실행 환경에서 logging 레벨을 INFO로 설정한다.

## 6.4 요청/응답 예시 및 API 명세 작성

요청 POST /api/chat, Content-Type: application/json, Authorization: Bearer <본인 시험 토큰>. 본문 예시:

```json
{"question":"hello"}
```

시험용 정상 응답 형식:

```json
{"answer":"DEMO: hello","chat_id":1,"request_id":"<실제 생성값>"}
```

위 ID는 형식 예시이지 실제 측정값이 아니다. FastAPI의 /openapi.json은 라우트 명세 확인에 활용한다. 자동 생성된 문서만으로 모든 사용자 정의 오류 계약을 설명할 수 없으므로 앞의 상태 코드 표 및 실제 테스트와 함께 사용한다. 실제 서버 주소, 브라우저, 외부 배포와 제공자 연결은 별도 검증한다. 동일 요청당 응답 제공 함수는 한 번 호출하도록 구성했으나 중복 요청 방지와 요청 수 계측은 후속 범위다.

## 평가 연결

[B7-1-E04](../evaluation/EVALUATION_GUIDE.md#b7-1-e04) · [B7-1-E21](../evaluation/EVALUATION_GUIDE.md#b7-1-e21) · [B7-1-E23](../evaluation/EVALUATION_GUIDE.md#b7-1-e23) · [B7-1-E39](../evaluation/EVALUATION_GUIDE.md#b7-1-e39) · [B7-1-E41](../evaluation/EVALUATION_GUIDE.md#b7-1-e41) · [B7-1-E42](../evaluation/EVALUATION_GUIDE.md#b7-1-e42) · [B7-1-E46](../evaluation/EVALUATION_GUIDE.md#b7-1-e46)

E21/E23의 인증·검증, E41/E46의 책임 분리와 흐름, E04/E39/E42의 기술 선택·유지보수·요청 관리와 연계한다. [추적표](../evaluation/traceability.md) 원문은 유지한다.

## 이해 확인

1. 401과 422의 차이는? — 인증 실패와 입력 검증 실패다.
2. 왜 사용자 ID를 본문에서 받지 않는가? — 다른 사용자의 기록에 접근하지 못하도록 서버 인증에서 결정한다.
3. 응답 제공 함수를 분리하는 이유는? — 실제 AI 비용 없이 오류와 정상 응답을 시험할 수 있다.
4. 504 변환 시험이 실제 네트워크 타임아웃을 보장하는가? — 아니다. 후속 외부 연결 시험이 필요하다.
5. 토큰과 질문을 로그에 남겨도 되는가? — 남기지 않고 요청 ID 및 이벤트로 추적한다.

## 다음 장

제7장. AI API 연동과 대화 문맥 유지.
