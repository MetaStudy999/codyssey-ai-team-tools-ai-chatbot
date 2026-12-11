# B7-1 제10장. 운영 로그와 장애 진단

> 교안 V1.0 · 공식 원문 4.5 및 6.1~6.2. 별도 학습용 FastAPI 요청·운영 로그 시험 10/10 PASS. 외부 AI·실제 네트워크·전체 서비스 통합 NOT_VERIFIED.

[제9장](09-web-chat-ui-and-ux.md) · [미션 원문](../mission.md) · [실습](../labs/10-operational-logs-and-diagnostics.md)

## 학습 목표

- 공식 요청/AI/DB 이벤트와 로그 수준·추적 ID를 설명한다.
- DB 및 외부 AI 장애를 안전하게 주입·관찰·복구한다.
- 민감정보를 제외한 오류 응답과 로그를 구분한다.

## 10.1 요청 수신·AI 호출/응답·DB 저장 성공/실패 이벤트

운영 로그(Log)는 서비스 동작을 시간순으로 기록한다. 공식 원문은 요청 수신, AI 호출, 응답 수신 또는 실패, DB 저장 성공 또는 실패를 요구한다. 요청 식별자(request_id)는 서버에서 UUID로 생성한다.

```mermaid
flowchart TD
 A[요청 수신] --> B[인증·입력·문맥 조회]
 B -->|정상| C[AI 호출 시작]
 C -->|성공| D[AI 응답 수신]
 D --> E[DB 저장]
 E -->|성공| F[응답과 request_id]
 B -->|실패| G[오류 로그 및 응답]
 C -->|실패| G
 E -->|실패| G
 F --> H[요청 종료]
 G --> H
```

DB 문맥 조회가 실패하면 AI 호출 시작을 기록하지 않는다. AI 실패 후에는 DB 저장 성공을 기록하지 않는다. DB 저장 실패는 503 오류로 처리하고 실제 저장 성공을 주장하지 않는다. 모의 AI 제공 함수는 이전 문맥과 현재 질문을 받지만 실제 외부 모델을 호출하지 않는다.

## 10.2 로그 위치·형식·수준·request_id 및 시간대

| 수준 | 예제 이벤트 |
|---|---|
| INFO(정보) | request_received, ai_call_start, ai_call_success, db_save_success, request_finished |
| WARNING(경고) | auth_failure, input_invalid, ai_call_failure |
| ERROR(오류) | db_failure, db_save_failure |

JSON(JavaScript Object Notation) 한 줄 형식으로 time, event, request_id, 필요한 오류 코드 또는 chat_id, 경과 시간을 남긴다. 수준은 Python logging의 레코드 속성에 둔다. 실제 출력 위치는 핸들러에 따라 달라진다. 이 예제는 시험에서 메모리 수집 핸들러를 사용한다. 운영에서는 표준 출력 수집 또는 제한된 파일 보존·회전 정책을 선택한다. UTC(협정 세계시) ISO 8601 시각을 기록하고 표시 화면에서 KST(한국 표준시)로 변환할 수 있다. perf_counter는 경과 시간용이다. 입력 모델 검증 오류는 별도 핸들러에서 추적 ID와 안전한 응답을 생성한다.

## 10.3 DB/백엔드 장애 원인·감지·복구

| 장애 | 응답 예제 | 진단/조치 |
|---|---|---|
| AI 응답 시간 초과 | 504 AI_TIMEOUT | 외부 제한 시간 및 호출 실패 로그 확인 |
| AI 요청 제한 | 429 AI_RATE_LIMIT | 제한 정책 확인, 즉시 자동 재시도 금지 |
| AI 기타 오류 | 502 AI_UNAVAILABLE | 외부 서비스와 응답 계약 점검 |
| DB 연결·조회·저장 오류 | 503 DB_UNAVAILABLE | 경로, 권한, 용량, 연결 및 DB 잠금 상태 확인 |
| 인증·입력 오류 | 401/422 | 인증 상태, 입력 조건 확인 |

실제 SQLite 임시 DB에 INSERT 거부 트리거를 추가하고 오류 응답 및 로그를 확인한 뒤 트리거를 제거하여 저장 복구를 시험한다. 운영 DB에는 적용하지 않는다. DB 조회 실패는 모의 예외 주입, 연결 실패는 존재하지 않는 임시 경로, AI 장애는 모의 제공자 예외로 재현한다. 실제 백엔드 프로세스 중단·재기동·외부 의존성 장애 대응은 아직 미검증이다.

## 10.4 로그를 통한 실제 오류 추적 및 민감정보 제외

응답 request_id를 로그의 동일 값과 대조한다. 질문·답변 원문, 비밀번호, 토큰, API 키, DB 오류 원문은 기록하지 않는다. 허용된 이벤트 및 코드만 기록하며 모델 검증 오류에서도 원래 입력값을 반환하지 않는다. 접근 로그·외부 라이브러리 로그까지 자동 마스킹되지는 않으므로 운영 설정을 별도 검토한다. 본 실습은 제6장 모델과 인증/DB, 제8장 오류 타입을 재사용한 별도 동기 진단 라우트다. 비동기 어댑터·제9장 UI·가입 및 조회 API와 하나의 운영 서비스로 합친 시험은 이후 단계다.

## 평가 연결

[B7-1-E10](../evaluation/EVALUATION_GUIDE.md#b7-1-e10) · [B7-1-E11](../evaluation/EVALUATION_GUIDE.md#b7-1-e11) · [B7-1-E15](../evaluation/EVALUATION_GUIDE.md#b7-1-e15) · [B7-1-E16](../evaluation/EVALUATION_GUIDE.md#b7-1-e16) · [B7-1-E17](../evaluation/EVALUATION_GUIDE.md#b7-1-e17) · [B7-1-E18](../evaluation/EVALUATION_GUIDE.md#b7-1-e18) · [B7-1-E19](../evaluation/EVALUATION_GUIDE.md#b7-1-e19) · [B7-1-E20](../evaluation/EVALUATION_GUIDE.md#b7-1-e20) · [B7-1-E26](../evaluation/EVALUATION_GUIDE.md#b7-1-e26) · [B7-1-E46](../evaluation/EVALUATION_GUIDE.md#b7-1-e46) · [B7-1-E47](../evaluation/EVALUATION_GUIDE.md#b7-1-e47). [추적표](../evaluation/traceability.md) 원문 유지. 실제 운영 환경의 로그 보존, 수집 및 재기동 근거는 미검증이다.

## 이해 확인

1. request_id의 역할은? — 같은 요청의 이벤트를 연결한다.
2. DB 조회 실패를 AI 실패로 기록하는가? — 아니다.
3. 503 이후 무조건 재시도하는가? — 아니다. 복구와 중복 여부를 확인한다.
4. 로그에 비밀번호와 질문을 기록하는가? — 아니다.
5. UTC를 사용하는 이유는? — 시간대가 다른 시스템의 기록을 대조하기 쉽다.

## 다음 장

제11장. 보안 및 설정 관리.
