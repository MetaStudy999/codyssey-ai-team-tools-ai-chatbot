# 미션 B7-1 · 15장 따라하기 학습 안내

[메인 README — 평가 보고서](../README.md) · [미션 원문](mission.md) · [평가 문항별 보고서](../README.md#ocr-평가-체크리스트-22문항) · [실전 평가 안내](evaluation/EVALUATION_GUIDE.md)

이 문서는 학습자용 목차와 교안·실습의 진입점이다. 기존 최상위 README의 15장·59개 세부 학습 항목과 당시 시험 상태를 변경하지 않고 옮겼다. 제품의 최신 구현 및 평가 확인 결과는 메인 README에서 관리한다.

- [장별 따라하기 (15장)](#장별-따라하기-15장)
- [개발 환경 및 빠른 시작](#개발-환경)
- [기능 시험 및 검증 방법](#기능-시험-및-검증-방법)

## 장별 따라하기 (15장)

공식 미션 및 평가항목을 근거로 새롭게 구성한 15장 학습 목차이다. 과거 자료는 [원본 백업](../backup/)에서 참고하며 15장 신규 교안·실습을 작성했다. 장별 문서 및 시험 상태는 작성 시점 기준이다. 평가 질문에서 다루는 기술은 학습 주제로 포함하되 공식 평가 문항 자체는 별도 문서에 유지한다. 원문에 명시되지 않은 기능은 설계 대안·검토 주제이며 신규 필수 구현 조건이 아니다.

### 제1장. 미션 이해와 서비스 기획

[제1장 따라하기 교안](chapters/01-mission-and-service-planning.md) · [제1장 실습](labs/01-mission-and-service-planning.md) — 문서 작성 완료, 실제 실습 미검증.

- 1.1 해결할 문제·타겟 사용자·서비스 가치 정의
- 1.2 핵심 사용자 시나리오와 공식 필수 결과물
- 1.3 기능 범위·학습 목표·팀 역할 설계

### 제2장. 개발환경 및 협업 체계 구축

[제2장 따라하기 교안](chapters/02-environment-and-team-collaboration.md) · [제2장 실습](labs/02-environment-and-team-collaboration.md) — 문서 작성 완료, 실제 실습 미검증.

- 2.1 Linux·Python·FastAPI 개발환경과 버전 확인
- 2.2 GitHub 저장소·브랜치 전략·기능별 작업 분담
- 2.3 PR 검토·병합과 실제 팀원별 유의미한 커밋 기록
- 2.4 환경 변수 예시·비밀 파일 제외 및 초기 실행 계획

### 제3장. 시스템 아키텍처와 기술 선택

[제3장 따라하기 교안](chapters/03-architecture-and-technology.md) · [제3장 실습](labs/03-architecture-and-technology.md) — 설계 문서 완료, 실제 서비스 미검증.

- 3.1 웹 UI·백엔드·AI API·DB·로그의 역할
- 3.2 요청·응답 및 데이터 흐름 설계
- 3.3 기술 선택 근거·대안 및 컴포넌트 책임 분리
- 3.4 API 계약·오류 모델 및 확장 지점 설계

### 제4장. 데이터베이스 설계와 대화 저장

[제4장 따라하기 교안](chapters/04-database-and-chat-storage.md) · [제4장 실습](labs/04-database-and-chat-storage.md) — 독립 시험 8/8 PASS, 인증·서비스 통합 및 사용자 환경 미검증.

- 4.1 관계형 DB·SQLite 권장 이유 및 대안
- 4.2 사용자·대화 테이블과 ERD 및 필수 필드
- 4.3 데이터 접근 계층·저장·조회·트랜잭션
- 4.4 사용자별 조회·DB 확인 가이드 및 시간대 처리

### 제5장. 회원가입·로그인 및 접근 제어

[제5장 따라하기 교안](chapters/05-authentication-and-access-control.md) · [제5장 실습](labs/05-authentication-and-access-control.md) — 독립 시험 10/10 PASS, 실제 서비스·사용자 환경 미검증.

- 5.1 인증(Authentication)과 인가(Authorization)
- 5.2 회원가입·로그인·비밀번호 보호
- 5.3 세션 또는 토큰 및 다중 기기·쿠키 위변조 대응 설계
- 5.4 비로그인 차단·사용자별 데이터 접근 검증

### 제6장. FastAPI 백엔드와 API 구현

[제6장 따라하기 교안](chapters/06-fastapi-backend-and-api.md) · [제6장 실습](labs/06-fastapi-backend-and-api.md) — HTTP 독립 시험 9/9 PASS, 전체 서비스 미검증.

- 6.1 라우팅·요청/응답 모델·입력 검증
- 6.2 챗봇 및 대화 조회 API와 상태 코드
- 6.3 핵심 함수와 모듈 책임·예외 처리
- 6.4 요청/응답 예시 및 API 명세 작성

### 제7장. AI API 연동과 대화 문맥 유지

[제7장 따라하기 교안](chapters/07-ai-api-and-context.md) · [제7장 실습](labs/07-ai-api-and-context.md) — 독립 모의 HTTP 시험 9/9 PASS, 실제 외부 연동 미검증.

- 7.1 서버에서 AI 호출 및 키 노출 방지
- 7.2 프롬프트·최근 N개/사용자별 문맥 구성 전략
- 7.3 외부 응답과 대화 DB 저장의 처리 흐름
- 7.4 AI 답변 품질 개선 및 정량·정성 측정 방법

### 제8장. 비동기 처리와 외부 API 장애 대응

[제8장 따라하기 교안](chapters/08-async-and-external-failure.md) · [제8장 실습](labs/08-async-and-external-failure.md) — 비동기 모의 HTTP 시험 10/10 PASS, 실제 서비스 미검증.

- 8.1 async/await·이벤트 루프 및 블로킹 작업 구분
- 8.2 타임아웃·429·외부 서비스 실패 처리
- 8.3 Retry/Fallback 및 제공자 교체의 설계 대안
- 8.4 네트워크 단절·중복 요청·안전한 재시도 검토

### 제9장. 웹 챗봇 UI와 사용자 경험

[제9장 따라하기 교안](chapters/09-web-chat-ui-and-ux.md) · [제9장 실습](labs/09-web-chat-ui-and-ux.md) — 오프라인 브라우저/HTTP 시험 9/9 PASS, 실제 네트워크 미검증.

- 9.1 로그인 상태에서 질문·응답 및 대화 조회 화면
- 9.2 응답 지연·진행 상태·오류 안내·재시도 흐름
- 9.3 UI/UX·반응형·키보드 Tab 접근성 점검
- 9.4 웹 표준·파비콘·오픈그래프·다국어 적용 여부 검토

### 제10장. 운영 로그와 장애 진단

[제10장 따라하기 교안](chapters/10-operational-logs-and-diagnostics.md) · [제10장 실습](labs/10-operational-logs-and-diagnostics.md) — 로그·장애 주입 시험 10/10 PASS, 실제 운영 미검증.

- 10.1 요청 수신·AI 호출/응답·DB 저장 성공/실패 이벤트
- 10.2 로그 위치·형식·수준·request_id 및 시간대
- 10.3 DB/백엔드 장애 원인·감지·복구
- 10.4 로그를 통한 실제 오류 추적 및 민감정보 제외

### 제11장. 보안 및 설정 관리

[제11장 따라하기 교안](chapters/11-security-and-configuration.md) · [제11장 실습](labs/11-security-and-configuration.md) — 독립 보안 시험 9/9 PASS, 실제 운영 통합 미검증.

- 11.1 환경 변수·.env 예시·.gitignore 및 키 목록
- 11.2 입력 검증·악의적인 입력과 데이터 접근 보호
- 11.3 인증·인가·쿠키 및 비밀 노출 검증
- 11.4 테스트 데이터와 운영 데이터 분리

### 제12장. 통합 실습 및 품질 검증

[제12장 따라하기 교안](chapters/12-integration-and-quality-verification.md) · [제12장 실습](labs/12-integration-and-quality-verification.md) — 오프라인 통합 시험 8/8 PASS, 실제 서비스 미검증.

- 12.1 회원가입·로그인·질문·문맥·대화 저장/조회 통합 시험
- 12.2 인증 실패·사용자 격리·입력 오류·AI/DB 실패 검증
- 12.3 불필요한 API 요청·코드 구조·유지보수성 점검
- 12.4 측정 조건·응답 시간·실제 로그와 화면 증거

### 제13장. 외부 배포 및 운영 확장

[제13장 따라하기 교안](chapters/13-deployment-and-operational-scaling.md) · [제13장 실습](labs/13-deployment-and-operational-scaling.md) — 배포 준비 7/7 및 기존 통합 8/8 PASS, 실제 외부 배포 미검증.

- 13.1 배포 환경·Docker와 VM의 차이 및 선택 근거
- 13.2 실행 방법·환경 변수·평가 시점 외부 URL 확인
- 13.3 캐시 정책·배포 후 캐시 무효화 검토
- 13.4 사용자 증가·병목·확장 구조 및 한계 분석

### 제14장. 팀 협업 결과 및 기술 문서

[제14장 따라하기 교안](chapters/14-team-collaboration-and-technical-documentation.md) · [제14장 실습](labs/14-team-collaboration-and-technical-documentation.md) — 독립 8/8 및 회귀 15/15 PASS, 실제 협업 조건 미검증.

- 14.1 브랜치·PR·병합과 팀원별 유의미한 커밋 10회 이상 대조
- 14.2 실제 개인별 역할·작업 요약과 AI 기여 구분
- 14.3 프로젝트 개요·아키텍처·API·DB·배포 문서
- 14.4 DB 조회 API/화면/SQL 등 확인 가이드 정리

### 제15장. 최종 통합 시연과 제출 자료

[제15장 따라하기 교안](chapters/15-final-demo-and-deliverables.md) · [제15장 실습](labs/15-final-demo-and-deliverables.md) — 오프라인 시연 8/8 및 회귀 23/23 PASS, 전체 교안 15/15장 작성 완료, 실제 최종 인수 미검증.

- 15.1 실제 외부 접속과 사용자 시나리오 시연
- 15.2 필수 산출물·실행 방법·검증 근거 정리
- 15.3 기술 선택·실제 구현 한계 및 확장 제안
- 15.4 포트폴리오용 성과·기여·공개 범위 정리

## 개발 환경
Python 3.12로 확인했다. FastAPI 등 고정한 직접 의존성은 [requirements.txt](../requirements.txt)에 있다.

## 빠른 시작
승인된 실습 환경에서 저장소를 내려받아 루트에서 실행한다. 기본값은 모의 모드이며 운영 데이터나 실제 AI 키를 사용하지 않는다.

```bash
git clone https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot.git
cd codyssey-ai-team-tools-ai-chatbot
git switch main
```

```bash
python3 -m venv .venv-b71
. .venv-b71/bin/activate
python -m pip install -r requirements.txt
CHAT_DB_PATH=data/chatbot-demo.sqlite3 AI_MODE=mock python -m uvicorn chatbot.app:create_app --factory --host 127.0.0.1 --port 8000 --no-access-log
```

`http://127.0.0.1:8000/`를 열고 테스트 계정을 등록한 뒤 로그인한다. 질문을 보내고 직전 질문의 내용을 다시 물어보면 모의 문맥 응답과 내 대화 기록을 확인할 수 있다. 기본 모의 모드에는 API 키가 필요 없다. `.env` 설정이 필요한 경우 [.env.example](../.env.example)과 [환경 설정](service.md#환경-설정)을 참조한다.

사용하는 환경 변수는 `CHAT_DB_PATH`, `CHAT_SESSION_SECONDS`, `AI_MODE`, `AI_API_URL`, `AI_MODEL`, `AI_API_KEY`, `AI_TIMEOUT_SECONDS`다. 환경 변수 값이 `.env` 설정보다 우선한다.

## 기능 시험 및 검증 방법
로그인/비로그인·사용자 격리, 빈 입력·길이, AI 성공/실패/타임아웃, 대화 저장·조회·DB 오류, 로그 이벤트, 배포 외부 접속, 실제 PR/커밋·팀 문서 일치 여부를 시험 대상으로 관리한다.

[요구사항·시험 추적표](evaluation/traceability.md). 시험 계획과 실제 결과를 구분한다. 기준 제품 및 최신 main의 실제 자동 시험은 [메인 README 검증 기록](../README.md#4-검증-결과-및-근거)에서 확인하며 서로 다른 후보의 결과를 구분한다.


제품 시험은 저장소 루트에서 수행한다.

```bash
python -W error::ResourceWarning -m unittest discover -s tests -p test_app.py -v
python -m pip install 'playwright==1.58.0'
python -m playwright install --only-shell chromium
python -W error::ResourceWarning -m unittest discover -s tests -p test_browser.py -v
python -W error::ResourceWarning -m unittest discover -s tests -p test_live_transport.py -v
```

브라우저와 HTTPS 전송 시험은 로컬 루프백 소켓을 사용한다. HTTPS 시험은 OpenSSL 명령으로 임시 인증서를 생성한다. 모든 시험은 임시 DB와 모의 AI를 사용한다. [실행 결과](progress.md#mission-next-20261212-02) · [평가 추적표](evaluation/traceability.md).

[서비스 기술 문서](service.md) · [데이터 사전과 ERD](knowledge/database.md) · [단계별 진행 기록](progress.md) · [메인 평가 보고서로 돌아가기](../README.md)
