# 미션 B7-1 · AI Chatbot

웹 기반 AI 챗봇 서비스 개발 프로젝트 — Linux·웹·DB·AI API를 통합해 로그인한 사용자의 질문에 응답하고 외부에서 접속 가능한 서비스를 개발한다.

> **평가자 진입점(2026-12-17):** [실제 서비스](https://b7-1-chatbot-staging.up.railway.app/) · [제품 브랜치](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/tree/mission/b7-1-dev-20261212-01) · [평가 화면 22문항 대응·현재 증거](docs/evaluation/b71-22-item-readiness-20261217.md). 아래 장별 시험은 작성 당시 기록이며 최신 배포/후보와 구분합니다.

**대상별 바로가기:** [AI 평가·전문가](docs/evaluation/EVALUATION_GUIDE.md) · [입문자](#13-장별-따라하기) · [개발자](#12-빠른-시작) · [발표·포트폴리오](#19-발표-및-포트폴리오) · [AI 운영 지침](AGENTS.md)

## 01. 프로젝트 소개
웹 기반 AI 챗봇 서비스 개발 프로젝트 — Linux·웹·DB·AI API를 통합해 로그인한 사용자의 질문에 응답하고 외부에서 접속 가능한 서비스를 개발한다.

## 02. 프로젝트 기본 정보
| 항목 | 내용 |
|---|---|
| 미션 | B7-1 |
| 분야 | AI/SW 기초 · Term Project |
| 학습시간 | 120시간 (공식 기준, 실제 투입 시간 아님) |
| 학습 목차 | 15장 (신규) |
| 필수/선택 | 필수 |
| 저장소 | https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot |

[공식 미션](docs/mission.md) · [공통 양식](README_TEMPLATE.md) · [맞춤형 운영 전략](docs/mission-profile.md)

## 03. 문제 정의
개별 기술을 서비스로 통합하여 사용자 질문에 응답하고 대화 맥락을 유지하며 장애를 추적할 수 있는 웹 애플리케이션이 필요하다. 주 사용자는 이전 질문을 이어서 묻고 자신의 기록을 확인하려는 학습자다.

## 04. 학습 목표
FastAPI 요청/응답·인증·접근 제어, AI 호출 및 문맥 유지, DB 저장/조회, 예외·로그 추적, PR 기반 팀 협업 및 배포를 설명한다.

## 05. 구현 현황
회원가입, 로그인·로그아웃, 사용자별 대화, AI 문맥 구성, 오류 안내, 요청별 운영 로그를 구현했다. Railway 외부 서비스와 이전 실제 AI 응답·DB 저장을 확인했다. 12월 17일 기준 제품 0b4b8f21, CI 137/137 및 배포 성공. 최신 후보의 실제 AI 재검증과 사람별 협업 증거는 별도 상태로 관리한다.

[10단계 진행 현황](docs/progress.md)

## 06. 핵심 기능
필수: 로그인 사용자 질문/응답 웹 UI, 회원가입·로그인 및 접근 제어, 서버 AI API 호출·문맥 유지, 사용자별 대화 저장/추적, 로그·오류·입력 검증, 외부 접속, PR 및 팀원별 유의미한 커밋 10회 이상, 기술 문서·DB 확인 가이드.

## 07. 기술 스택
Python·FastAPI가 HTTP를 처리하고 SQLite가 계정과 대화를 보관한다. 웹 화면은 HTML·CSS·JavaScript로 구성했고 서버의 HTTPX 어댑터가 AI를 호출한다.

## 08. 시스템 아키텍처
브라우저 → FastAPI 인증·입력 검증 → SQLite 사용자 문맥 조회 → 서버 AI 어댑터 → SQLite 저장 → 화면 표시. API 명세, 구성도, DB 확인 방법은 [서비스 기술 문서](docs/service.md)에 있다.

## 09. 내부 동작 원리
로그인 확인 → 질문 수신·검증 → 이전 대화 구성 → AI 호출(타임아웃/실패 처리) → 응답 표시·DB 저장 → 사용자의 로그 조회. 비인증 요청과 다른 사용자 데이터 접근을 차단한다.

## 10. 프로젝트 구조

**처음 보는 사람과 AI의 탐색 순서:** [통합 설계 표준](docs/engineering-design-standard.md) → [업무 지식 지도](docs/knowledge/README.md) → [데이터 사전·ERD](docs/knowledge/database.md) → [API·코드·시험 연결](docs/knowledge/traceability.yaml) → [개선 실행 기록](docs/engineering-improvement-execution.md) → [평가·발표 연결](docs/presentation/README.md). 기존 공식 평가 및 15장 교안은 유지한다.

**DB 평가 설명:** [ERD 평가 발표 목차 25개](docs/presentation/erd-evaluation-outline.md) · [상세 ERD 및 데이터 사전](docs/knowledge/database.md).

[미션](docs/mission.md), [확정 평가](docs/evaluation/criteria.md), [추적표](docs/evaluation/traceability.md), [보관 자료](backup/). [백엔드](src/backend/chatbot/) · [프런트엔드](src/frontend/), [환경 변수 예시](.env.example), [시험](tests/).

## 11. 개발환경
Python 3.12로 확인했다. FastAPI 등 고정한 직접 의존성은 [requirements.txt](requirements.txt)에 있다.

## 12. 빠른 시작
저장소 루트에서 실행한다.

```bash
python3 -m venv .venv-b71
. .venv-b71/bin/activate
python -m pip install -r requirements.txt
AI_MODE=mock python -m uvicorn chatbot.app:create_app --factory --host 127.0.0.1 --port 8000 --no-access-log
```

`http://127.0.0.1:8000/`를 열고 테스트 계정을 등록한 뒤 로그인한다. 질문을 보내고 직전 질문의 내용을 다시 물어보면 모의 문맥 응답과 내 대화 기록을 확인할 수 있다. 기본 모의 모드에는 API 키가 필요 없다. `.env` 설정이 필요한 경우 [.env.example](.env.example)과 [환경 설정](docs/service.md#환경-설정)을 참조한다.

사용하는 환경 변수는 `CHAT_DB_PATH`, `CHAT_SESSION_SECONDS`, `AI_MODE`, `AI_API_URL`, `AI_MODEL`, `AI_API_KEY`, `AI_TIMEOUT_SECONDS`다. 환경 변수 값이 `.env` 설정보다 우선한다.

## 13. 장별 따라하기

공식 미션 및 평가항목을 근거로 새롭게 구성한 15장 학습 목차이다. 과거 자료는 [원본 백업](backup/)에서 참고하며 신규 교안·실습 15장 작성 완료이며 실제 실행 증거는 장별 시점과 구분한다. 평가 질문에서 다루는 기술은 학습 주제로 포함하되 공식 평가 문항 자체는 별도 문서에 유지한다. 원문에 명시되지 않은 기능은 설계 대안·검토 주제이며 신규 필수 구현 조건이 아니다.

### 제1장. 미션 이해와 서비스 기획

[제1장 따라하기 교안](docs/chapters/01-mission-and-service-planning.md) · [제1장 실습](docs/labs/01-mission-and-service-planning.md) — 문서 작성 완료, 실제 실습 미검증.

- 1.1 해결할 문제·타겟 사용자·서비스 가치 정의
- 1.2 핵심 사용자 시나리오와 공식 필수 결과물
- 1.3 기능 범위·학습 목표·팀 역할 설계

### 제2장. 개발환경 및 협업 체계 구축

[제2장 따라하기 교안](docs/chapters/02-environment-and-team-collaboration.md) · [제2장 실습](docs/labs/02-environment-and-team-collaboration.md) — 문서 작성 완료, 실제 실습 미검증.

- 2.1 Linux·Python·FastAPI 개발환경과 버전 확인
- 2.2 GitHub 저장소·브랜치 전략·기능별 작업 분담
- 2.3 PR 검토·병합과 실제 팀원별 유의미한 커밋 기록
- 2.4 환경 변수 예시·비밀 파일 제외 및 초기 실행 계획

### 제3장. 시스템 아키텍처와 기술 선택

[제3장 따라하기 교안](docs/chapters/03-architecture-and-technology.md) · [제3장 실습](docs/labs/03-architecture-and-technology.md) — 설계 문서 완료, 실제 서비스 미검증.

- 3.1 웹 UI·백엔드·AI API·DB·로그의 역할
- 3.2 요청·응답 및 데이터 흐름 설계
- 3.3 기술 선택 근거·대안 및 컴포넌트 책임 분리
- 3.4 API 계약·오류 모델 및 확장 지점 설계

### 제4장. 데이터베이스 설계와 대화 저장

[제4장 따라하기 교안](docs/chapters/04-database-and-chat-storage.md) · [제4장 실습](docs/labs/04-database-and-chat-storage.md) — 독립 시험 8/8 PASS, 인증·서비스 통합 및 사용자 환경 미검증.

- 4.1 관계형 DB·SQLite 권장 이유 및 대안
- 4.2 사용자·대화 테이블과 ERD 및 필수 필드
- 4.3 데이터 접근 계층·저장·조회·트랜잭션
- 4.4 사용자별 조회·DB 확인 가이드 및 시간대 처리

### 제5장. 회원가입·로그인 및 접근 제어

[제5장 따라하기 교안](docs/chapters/05-authentication-and-access-control.md) · [제5장 실습](docs/labs/05-authentication-and-access-control.md) — 독립 시험 10/10 PASS, 실제 서비스·사용자 환경 미검증.

- 5.1 인증(Authentication)과 인가(Authorization)
- 5.2 회원가입·로그인·비밀번호 보호
- 5.3 세션 또는 토큰 및 다중 기기·쿠키 위변조 대응 설계
- 5.4 비로그인 차단·사용자별 데이터 접근 검증

### 제6장. FastAPI 백엔드와 API 구현

[제6장 따라하기 교안](docs/chapters/06-fastapi-backend-and-api.md) · [제6장 실습](docs/labs/06-fastapi-backend-and-api.md) — HTTP 독립 시험 9/9 PASS, 전체 서비스 미검증.

- 6.1 라우팅·요청/응답 모델·입력 검증
- 6.2 챗봇 및 대화 조회 API와 상태 코드
- 6.3 핵심 함수와 모듈 책임·예외 처리
- 6.4 요청/응답 예시 및 API 명세 작성

### 제7장. AI API 연동과 대화 문맥 유지

[제7장 따라하기 교안](docs/chapters/07-ai-api-and-context.md) · [제7장 실습](docs/labs/07-ai-api-and-context.md) — 독립 모의 HTTP 시험 9/9 PASS, 실제 외부 연동 미검증.

- 7.1 서버에서 AI 호출 및 키 노출 방지
- 7.2 프롬프트·최근 N개/사용자별 문맥 구성 전략
- 7.3 외부 응답과 대화 DB 저장의 처리 흐름
- 7.4 AI 답변 품질 개선 및 정량·정성 측정 방법

### 제8장. 비동기 처리와 외부 API 장애 대응

[제8장 따라하기 교안](docs/chapters/08-async-and-external-failure.md) · [제8장 실습](docs/labs/08-async-and-external-failure.md) — 비동기 모의 HTTP 시험 10/10 PASS, 실제 서비스 미검증.

- 8.1 async/await·이벤트 루프 및 블로킹 작업 구분
- 8.2 타임아웃·429·외부 서비스 실패 처리
- 8.3 Retry/Fallback 및 제공자 교체의 설계 대안
- 8.4 네트워크 단절·중복 요청·안전한 재시도 검토

### 제9장. 웹 챗봇 UI와 사용자 경험

[제9장 따라하기 교안](docs/chapters/09-web-chat-ui-and-ux.md) · [제9장 실습](docs/labs/09-web-chat-ui-and-ux.md) — 오프라인 브라우저/HTTP 시험 9/9 PASS, 실제 네트워크 미검증.

- 9.1 로그인 상태에서 질문·응답 및 대화 조회 화면
- 9.2 응답 지연·진행 상태·오류 안내·재시도 흐름
- 9.3 UI/UX·반응형·키보드 Tab 접근성 점검
- 9.4 웹 표준·파비콘·오픈그래프·다국어 적용 여부 검토

### 제10장. 운영 로그와 장애 진단

[제10장 따라하기 교안](docs/chapters/10-operational-logs-and-diagnostics.md) · [제10장 실습](docs/labs/10-operational-logs-and-diagnostics.md) — 로그·장애 주입 시험 10/10 PASS, 실제 운영 미검증.

- 10.1 요청 수신·AI 호출/응답·DB 저장 성공/실패 이벤트
- 10.2 로그 위치·형식·수준·request_id 및 시간대
- 10.3 DB/백엔드 장애 원인·감지·복구
- 10.4 로그를 통한 실제 오류 추적 및 민감정보 제외

### 제11장. 보안 및 설정 관리

[제11장 따라하기 교안](docs/chapters/11-security-and-configuration.md) · [제11장 실습](docs/labs/11-security-and-configuration.md) — 독립 보안 시험 9/9 PASS, 실제 운영 통합 미검증.

- 11.1 환경 변수·.env 예시·.gitignore 및 키 목록
- 11.2 입력 검증·악의적인 입력과 데이터 접근 보호
- 11.3 인증·인가·쿠키 및 비밀 노출 검증
- 11.4 테스트 데이터와 운영 데이터 분리

### 제12장. 통합 실습 및 품질 검증

[제12장 따라하기 교안](docs/chapters/12-integration-and-quality-verification.md) · [제12장 실습](docs/labs/12-integration-and-quality-verification.md) — 오프라인 통합 시험 8/8 PASS, 실제 서비스 미검증.

- 12.1 회원가입·로그인·질문·문맥·대화 저장/조회 통합 시험
- 12.2 인증 실패·사용자 격리·입력 오류·AI/DB 실패 검증
- 12.3 불필요한 API 요청·코드 구조·유지보수성 점검
- 12.4 측정 조건·응답 시간·실제 로그와 화면 증거

### 제13장. 외부 배포 및 운영 확장

[제13장 따라하기 교안](docs/chapters/13-deployment-and-operational-scaling.md) · [제13장 실습](docs/labs/13-deployment-and-operational-scaling.md) — 배포 준비 7/7 및 기존 통합 8/8 PASS, 실제 외부 배포 미검증.

- 13.1 배포 환경·Docker와 VM의 차이 및 선택 근거
- 13.2 실행 방법·환경 변수·평가 시점 외부 URL 확인
- 13.3 캐시 정책·배포 후 캐시 무효화 검토
- 13.4 사용자 증가·병목·확장 구조 및 한계 분석

### 제14장. 팀 협업 결과 및 기술 문서

[제14장 따라하기 교안](docs/chapters/14-team-collaboration-and-technical-documentation.md) · [제14장 실습](docs/labs/14-team-collaboration-and-technical-documentation.md) — 독립 8/8 및 회귀 15/15 PASS, 실제 협업 조건 미검증.

- 14.1 브랜치·PR·병합과 팀원별 유의미한 커밋 10회 이상 대조
- 14.2 실제 개인별 역할·작업 요약과 AI 기여 구분
- 14.3 프로젝트 개요·아키텍처·API·DB·배포 문서
- 14.4 DB 조회 API/화면/SQL 등 확인 가이드 정리

### 제15장. 최종 통합 시연과 제출 자료

[제15장 따라하기 교안](docs/chapters/15-final-demo-and-deliverables.md) · [제15장 실습](docs/labs/15-final-demo-and-deliverables.md) — 오프라인 시연 8/8 및 회귀 23/23 PASS, 전체 교안 15/15장 작성 완료, 실제 최종 인수 미검증.

- 15.1 실제 외부 접속과 사용자 시나리오 시연
- 15.2 필수 산출물·실행 방법·검증 근거 정리
- 15.3 기술 선택·실제 구현 한계 및 확장 제안
- 15.4 포트폴리오용 성과·기여·공개 범위 정리

## 14. 실행 화면 및 시연

[실제 서비스](https://b7-1-chatbot-staging.up.railway.app/)에서 회원가입·로그인 → 질문 → 이전 문맥과 답변 확인 → 내 기록 새로고침 → 로그아웃 순서로 시연한다. 실제 AI는 승인된 시험 계정 및 남은 호출 한도 확인 후 실행한다.

## 15. 기능 시험 및 검증

제품 시험은 저장소 루트에서 수행한다.

```bash
python -W error::ResourceWarning -m unittest discover -s tests -p test_app.py -v
python -m pip install 'playwright==1.58.0'
python -m playwright install --only-shell chromium
python -W error::ResourceWarning -m unittest discover -s tests -p test_browser.py -v
python -W error::ResourceWarning -m unittest discover -s tests -p test_live_transport.py -v
```

브라우저와 HTTPS 전송 시험은 로컬 루프백 소켓을 사용한다. HTTPS 시험은 OpenSSL 명령으로 임시 인증서를 생성한다. 모든 시험은 임시 DB와 모의 AI를 사용한다. [실행 결과](docs/progress.md#mission-next-20261212-02) · [평가 추적표](docs/evaluation/traceability.md).

## 16. 평가 준비
[공식 평가 원문](docs/evaluation/criteria.md) · [요구사항 및 평가 추적표](docs/evaluation/traceability.md) · [미션 요구사항](docs/mission.md)

기존 확정 평가 원문을 유지했으며 주 질문과 하위 질문을 분리하여 47개 추적 ID로 연결했다. 이는 내부 관리 단위 수이며 공식 배점이 아니다. 문항별 평가 사전 설계 및 학습 장 연결을 반영했다. 문항별 제품 근거와 미확인 항목은 [진행 기록](docs/progress.md#mission-dev-20261212-01)에 연결했다.

[실전 평가 안내](docs/evaluation/EVALUATION_GUIDE.md) · [답변 초안](docs/evaluation/answers.md) · [근거 목록](docs/evaluation/evidence.md) · [재현 계획](docs/evaluation/reproduction.md) · [모의 평가](docs/evaluation/rehearsal.md). 공식 채점 방식 및 점수는 확인되지 않았다.

## 17. 트러블슈팅
화면의 요청 ID로 서버 이벤트를 조회한다. 429·타임아웃·DB 오류와 재시도 확인 방법은 [서비스 기술 문서](docs/service.md)에 있다.

## 18. 한계 및 확장 방향
화면 언어는 한국어다. 키보드 탐색과 모바일 너비를 확인했다. 전체 접근성 적합성, 다중 워커·부하 성능, 외부 AI 답변 품질의 실측은 남아 있다.

## 19. 발표 및 포트폴리오

[슬라이드 원고](docs/presentation/slides.md) · [발표 대본](docs/presentation/script.md) · [핵심 시연 절차](docs/presentation/demo.md) · [포트폴리오 요약](docs/presentation/portfolio.md).

[문항별 제품 답변·재현](docs/evaluation/product-review.md) · [학습자 모의 평가 체크리스트](docs/evaluation/learner-rehearsal.md) · [외부 검증 승인과 실행 절차](docs/evaluation/external-verification.md). 과거 외부 환경 검증은 수행되었다. 최신 배포 후 인증된 고객 실제 AI 시연 및 학습자 직접 리허설은 별도로 확인한다.

## 20. 개발 이력 및 참고 자료
공식 미션과 사용자 확정 평가 원문 및 17장 목차를 보존했다. 사람 팀원과 AI 역할을 구분하며 실제 기여·커밋·배포는 별도 확인한다.

[제품 Git 이력](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/commits/mission/b7-1-dev-20261212-01) · [PR #39](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/pull/39) · [원본 백업](backup/) · [이전 목차 원본(참고)](backup/README.md) · [공통 운영 지침](AGENTS.md). 기술 선택 기록·라이선스·사용자 직접 수행 기록은 확인 후 반영한다.
