# B7-1 제11장. 보안 및 설정 관리

> 교안 V1.0 · 원문 4.2~4.5, 6.1~6.2. 별도 보안 실습 9/9 PASS. 실제 배포·브라우저 쿠키 동작·전체 서비스 통합 NOT_VERIFIED.

[제10장](10-operational-logs-and-diagnostics.md) · [미션 원문](../mission.md) · [실습](../labs/11-security-and-configuration.md)

## 학습 목표

- 서버 설정과 민감정보를 분리하고 누락·잘못된 설정을 거부한다.
- 인증과 인가, 입력 검증 및 데이터 격리의 차이를 설명한다.
- 쿠키 보안 속성, 변조 거부 및 서버 세션 폐기를 실습한다.

## 11.1 환경 변수·.env 예시·.gitignore 및 키 목록

원문은 API 키·DB 비밀번호 등 민감정보의 환경 변수 관리, .env의 Git 제외, README의 키 이름 및 설정 방법을 요구한다. 예제 설정은 다음과 같다.

| 키 | 역할 |
|---|---|
| AI_API_KEY | 서버 AI 제공자 인증 |
| AI_MODEL | 선택한 모델 |
| AI_API_URL | 신뢰할 서버 설정의 HTTPS 주소 |
| AI_TIMEOUT_SECONDS | 예제 기본 10초, 양수 및 유한 값 |
| DATABASE_URL | 데이터베이스 설정 이름 |

.env.example에는 키 이름과 빈 값만 제공한다. .env를 사용한다면 승인된 로더 또는 배포 서비스의 환경 변수 관리 기능을 선택한다. 이 실습의 read_config는 os.environ에서 값을 읽으며 .env 자동 로드는 하지 않는다. 현재 SQLite 예제는 실제 DB 경로를 별도 인자로 받으므로 DATABASE_URL 연결은 아직 설계 후보이다. 키가 누락되면 이름만 오류로 표시한다. URL 형식의 HTTPS 검사만으로 신뢰 대상 검증을 완료한 것은 아니다. 운영에서는 제공자 허용 목록, TLS 검증, 비밀 저장 및 회전을 검토한다.

## 11.2 입력 검증·악의적인 입력과 데이터 접근 보호

Pydantic 요청 모델은 길이와 추가 필드를 검사한다. 서버가 인증 결과에서 사용자 ID를 얻으며 요청 JSON의 user_id를 신뢰하지 않는다. SQL 값은 매개변수로 전달한다. SQL 삽입(SQL Injection)처럼 보이는 문자열도 일반 문자로 저장할 수 있으며 무조건 차단할 필요는 없다. 화면은 제9장 textContent 방식을 유지한다. 검증 오류에 비밀번호나 실제 입력값을 되돌려 보내지 않는다. 모든 공격 유형을 시험한 것은 아니다.

## 11.3 인증·인가·쿠키 및 비밀 노출 검증

인증(Authentication)은 사용자가 누구인지 확인하고 인가(Authorization)는 해당 자원에 접근할 권한을 확인한다. 제5장의 무작위 토큰·서버 지문·만료 및 개별 로그아웃을 재사용한다. 제9장의 Bearer 인증은 변경하지 않는다. 본 장에서는 별도 학습용 쿠키 라우트로 차이를 확인한다.

| 속성/정책 | 의미 |
|---|---|
| Secure | HTTPS 전송 제한 |
| HttpOnly | 브라우저 JavaScript의 쿠키 직접 읽기 제한 |
| SameSite=Strict | 사이트 간 쿠키 전송 제한 |
| __Host- 접두어 | Secure, Path=/, Domain 미지정 조건의 호스트 범위 |
| Origin 검사 | 변경 요청의 사이트 간 위조(CSRF) 방어 중 하나 |
| 서버 세션 삭제 | 로그아웃한 세션 토큰을 서버에서도 거부 |

쿠키는 무작위 세션 토큰을 담는다. 변조된 값은 저장된 지문과 일치하지 않아 거부된다. 실제 유효 토큰 탈취 대응은 별도 보안 조치가 필요하다. 시험은 쿠키 응답 헤더와 TestClient 요청을 확인하며 실제 브라우저에서 쿠키 전송 정책을 재현한 것은 아니다. 로그인 쿠키 발급 경로, 전체 라우트 적용, CSRF 전체 대응, 속도 제한, 비밀번호 정책, 운영 보안 검토는 후속 통합 범위다.

## 11.4 테스트 데이터와 운영 데이터 분리

테스트 전용 임시 폴더 및 security-test.db를 사용한다. 경로 제한은 실수 방지 보조장치이며 운영 환경과 강제 격리하는 보안 경계는 아니다. 사용자 A/B, 가상 토큰, 모의 답변을 사용하고 실제 AI 호출을 하지 않는다. 응답에 Cache-Control: no-store를 적용한다. 서버 로그 및 외부 라이브러리의 실제 로그 수집·마스킹은 제10장과 함께 후속 검증한다. 테스트용 비밀번호를 운영에 쓰지 않는다.

## 평가 연결

[B7-1-E08](../evaluation/EVALUATION_GUIDE.md#b7-1-e08) · [B7-1-E17](../evaluation/EVALUATION_GUIDE.md#b7-1-e17) · [B7-1-E21](../evaluation/EVALUATION_GUIDE.md#b7-1-e21) · [B7-1-E22](../evaluation/EVALUATION_GUIDE.md#b7-1-e22) · [B7-1-E23](../evaluation/EVALUATION_GUIDE.md#b7-1-e23) · [B7-1-E24](../evaluation/EVALUATION_GUIDE.md#b7-1-e24). [추적표](../evaluation/traceability.md) 원문을 유지한다. 실제 운영 전체 보안의 PASS는 아니다.

## 이해 확인

1. .gitignore가 이전 커밋의 비밀을 제거하는가? — 아니다. 노출 키를 폐기하고 별도 이력 조치가 필요하다.
2. 사용자 ID를 어디에서 얻는가? — 서버 인증 결과에서 얻는다.
3. HttpOnly만으로 CSRF가 해결되는가? — 아니다. SameSite, Origin 등 별도 검토가 필요하다.
4. 로그아웃 후 다른 기기도 종료되는가? — 예제는 해당 세션만 폐기한다.
5. TestClient 시험이 실제 HTTPS 검증인가? — 아니다.

## 다음 장

제12장. 통합 실습 및 품질 검증.
