# B7-1 진행 관리

- 기준: 2026-12-12 문서 표준화 V1.3.0. [미션](mission.md) · [확정 평가](evaluation/criteria.md) · [추적표](evaluation/traceability.md) · [README](../README.md).
- 과거 17장 고정 조건 취소, 신규 15장 재설계. 공식 미션·평가 원문과 백업 유지. 문서 완료와 실제 서비스·실행·학습자 이해도 및 팀 기여는 별개.

| 단계 | 상태 | 근거 |
|---|---|---|
| 01 미션 원문 분석 | DONE | 제공 원문 확보 |
| 02 공식 평가항목 분석 | DONE | 47개 주·하위 질문 원문·ID 유지 |
| 03 평가 대응 사전 설계 | DONE | 답변·근거·재현·심화 초안 47개, 시험 미실시 |
| 04 학습 목차 검토 및 연결 | DONE | 현행 15장과 평가 ID 연결 |
| 05 장별 따라하기 교안 | COMPLETE | 현행 15장 중 제1~15장 작성 완료 (15/15); 기존 자료 유지 |
| 06 장별 실습 및 개발 | IN_PROGRESS | 단일 워커 제품, Docker, Railway 외부 HTTPS 배포 완료. 실제 AI·팀 기여 근거 미확인 |
| 07 실제 검증 및 근거 확보 | IN_PROGRESS | 기존 로컬 19/19, 컨테이너 7/7, 외부 HTTPS 6/6 PASS(모의 AI). 실제 AI와 사용자 독립 수행 미확인 |
| 08 평가 대응 자료 최종 완성 | IN_PROGRESS | 47/47개 제품 답변·설명·증거·재현을 연결했다. 로컬·모의 PASS 29/47, NOT_VERIFIED 18/47. 외부 접속 근거 확보, 실제 AI·팀 근거 미확보. 기존 29/47 집계는 별도 대조 전 유지 |
| 09 발표 및 포트폴리오 제작 | DONE | 슬라이드 원고 10장 분량, 7분 제안 대본, 핵심 시연 절차, 포트폴리오 요약 작성·문서 점검 완료 |
| 10 독립 모의 평가 및 최종 인수 | IN_PROGRESS | 공식 문항 기반 질문 11개와 재현 체크리스트 7개 준비. 학습자 직접 수행·공식 평가·최종 인수 미실시 |

## 문서 표준화
초기 표준화 6종 반영 후 사용자 요청에 따라 AGENTS/README_TEMPLATE/README/mission-profile/progress 5종 갱신. 추적표·공식 원문·백업 유지. 실제 구현·실습·배포·팀원별 기여 및 PR 검증은 범위 밖. 다음 작업은 승인된 장 또는 요청 범위만 수행한다.

## 이전 이력
[표준화 전 진행 기록](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/d199861d5f1c7d75f678c28175bba7c4cab117f2/docs/progress.md). [기존 자료](../backup/).

## 평가 우선 적용 당시 기록
[평가 현장 안내](evaluation/EVALUATION_GUIDE.md). DRAFTED 47/47, 실제 VERIFIED/REPRODUCED/REHEARSED/READY 각 0/47. 다음은 장별 교안·실습과 해당 평가 자료 보완이다.

## 현행 제1장 작성 기록

- [교안](chapters/01-mission-and-service-planning.md) · [실습](labs/01-mission-and-service-planning.md): 문서 작성 완료.
- 관련 기초 평가 ID: B7-1-E01, B7-1-E02, B7-1-E03, B7-1-E21, B7-1-E25, B7-1-E26, B7-1-E29, B7-1-E30, B7-1-E31, B7-1-E46. 기존 추적표 및 공식 원문 유지.
- 실제 명령 실행·미션 구현·시험 증거·학습자 숙달: NOT_VERIFIED. 다음: 제2장. 개발환경 및 협업 체계 구축.

## 현행 제2장 작성 기록

- [교안](chapters/02-environment-and-team-collaboration.md) · [실습](labs/02-environment-and-team-collaboration.md): 작성 완료.
- 관련 기초·협업 평가 ID: B7-1-E03, B7-1-E04, B7-1-E21, B7-1-E23, B7-1-E39, B7-1-E40, B7-1-E41, B7-1-E45. 기존 추적표 및 공식 원문 유지.
- 실제 구현·팀 협업·배포·사용자 환경 실행·숙달: NOT_VERIFIED. 다음: 제3장. 시스템 아키텍처와 기술 선택.

## 현행 제3장 작성 기록

- [교안](chapters/03-architecture-and-technology.md) · [실습](labs/03-architecture-and-technology.md): 작성 완료.
- B7-1-E03/E04/E05/E07/E14/E39/E41/E46 연결. 공식 원문 및 추적표 유지.
- API/오류 계약과 기술 선택은 설계 후보. 실제 AI 호출·DB·인증·팀 협업·배포·사용자 숙달 NOT_VERIFIED.
- 다음: 제4장. 데이터베이스 설계와 대화 저장.

## 현행 제4장 작성 기록

- [교안](chapters/04-database-and-chat-storage.md) · [실습](labs/04-database-and-chat-storage.md): 작성 완료.
- Python 3.13.5 독립 시험 8/8 PASS. 코드 지문 및 조건은 실습 문서 참조.
- 평가 ID: B7-1-E04, B7-1-E06, B7-1-E18, B7-1-E19, B7-1-E41, B7-1-E46, B7-1-E47. 공식 추적표 유지. 실제 인증·API·AI·배포 및 사용자 숙달 NOT_VERIFIED.
- 다음: 제5장. 회원가입·로그인 및 접근 제어.

## 현행 제5장 작성 기록

- [교안](chapters/05-authentication-and-access-control.md) · [실습](labs/05-authentication-and-access-control.md): 작성 완료.
- Python 3.13.5 독립 시험 10/10 PASS. 코드 지문·조건은 실습 문서 참조.
- 평가 ID: B7-1-E21, B7-1-E22, B7-1-E24, B7-1-E41, B7-1-E46. 공식 추적표 유지. 실제 웹 인증·AI·배포·사용자 숙달 NOT_VERIFIED.
- 다음: 제6장. FastAPI 백엔드와 API 구현.

## 현행 제6장 작성 기록

- [교안](chapters/06-fastapi-backend-and-api.md) · [실습](labs/06-fastapi-backend-and-api.md): 작성 완료.
- TestClient 독립 시험 9/9 PASS, 버전 및 코드 지문은 실습 문서 참조.
- 평가 ID: B7-1-E04, B7-1-E21, B7-1-E23, B7-1-E39, B7-1-E41, B7-1-E42, B7-1-E46. 공식 추적표 유지. 외부 AI·실제 서비스·사용자 숙달 NOT_VERIFIED.
- 다음: 제7장. AI API 연동과 대화 문맥 유지.

## 현행 제7장 작성 기록

- [교안](chapters/07-ai-api-and-context.md) · [실습](labs/07-ai-api-and-context.md): 작성 완료.
- 독립 모의 HTTP·문맥 시험 9/9 PASS, 버전과 파일 지문은 실습 문서 참조.
- 평가 ID: B7-1-E06, B7-1-E10, B7-1-E12, B7-1-E14, B7-1-E32, B7-1-E33, B7-1-E41, B7-1-E42, B7-1-E43, B7-1-E44, B7-1-E46. 공식 추적표 유지. 외부 AI·실제 라우트 통합·사용자 숙달 NOT_VERIFIED.
- 다음: 제8장. 비동기 처리와 외부 API 장애 대응.

## 현행 제8장 작성 기록

- [교안](chapters/08-async-and-external-failure.md) · [실습](labs/08-async-and-external-failure.md): 완료.
- 독립 모의 HTTP 시험 10/10 PASS. 코드 지문·환경은 실습 문서 참조.
- 평가 ID: B7-1-E06, B7-1-E10, B7-1-E11, B7-1-E12, B7-1-E13, B7-1-E15, B7-1-E18, B7-1-E25, B7-1-E26, B7-1-E27, B7-1-E28, B7-1-E32, B7-1-E33, B7-1-E34. 공식 추적표 유지. 실제 통합·외부 연동·사용자 숙달 NOT_VERIFIED.
- 다음: 제9장. 웹 챗봇 UI와 사용자 경험.

## 현행 제9장 작성 기록

- [교안](chapters/09-web-chat-ui-and-ux.md) · [실습](labs/09-web-chat-ui-and-ux.md): 작성 완료.
- 오프라인 Chromium/TestClient 9/9 PASS. 로컬 네트워크 차단으로 실제 소켓 시험 BLOCKED; 실제 서비스·외부 AI·사용자 숙달 NOT_VERIFIED.
- 평가 ID: B7-1-E02, B7-1-E08, B7-1-E09, B7-1-E23, B7-1-E25, B7-1-E26, B7-1-E27, B7-1-E28, B7-1-E29, B7-1-E30, B7-1-E31, B7-1-E35, B7-1-E36, B7-1-E37, B7-1-E38, B7-1-E42. 원문·추적표 유지. 다음: 제10장. 운영 로그와 장애 진단.

## 현행 제10장 작성 기록

- [교안](chapters/10-operational-logs-and-diagnostics.md) · [실습](labs/10-operational-logs-and-diagnostics.md): 작성 완료.
- 독립 로그·장애 주입 10/10 PASS. 실제 임시 SQLite 저장 실패·복구, 모의 AI 및 조회 오류 시험. 평가 ID B7-1-E10, B7-1-E11, B7-1-E15, B7-1-E16, B7-1-E17, B7-1-E18, B7-1-E19, B7-1-E20, B7-1-E26, B7-1-E46, B7-1-E47.
- 원문·추적표 유지. 실제 외부 AI·전체 운영·사용자 숙달 NOT_VERIFIED. 다음: 제11장. 보안 및 설정 관리.

## 현행 제11장 작성 기록

- [교안](chapters/11-security-and-configuration.md) · [실습](labs/11-security-and-configuration.md): 작성 완료.
- 독립 보안 시험 9/9 PASS, 평가 ID B7-1-E08, B7-1-E17, B7-1-E21, B7-1-E22, B7-1-E23, B7-1-E24. 기존 Bearer 서비스 유지, 쿠키 실습 분리.
- 실제 브라우저/HTTPS·운영 보안·전체 통합·사용자 숙달 NOT_VERIFIED. 다음: 제12장. 통합 실습 및 품질 검증.

## 현행 제12장 작성 기록

- [교안](chapters/12-integration-and-quality-verification.md) · [실습](labs/12-integration-and-quality-verification.md): 작성 완료.
- 실제 임시 SQLite 및 모의 비동기 HTTP 통합 시험 8/8 PASS. 평가 ID B7-1-E05, B7-1-E20, B7-1-E28, B7-1-E35, B7-1-E36, B7-1-E40, B7-1-E42, B7-1-E43, B7-1-E44.
- 실제 외부 AI·브라우저 네트워크·배포·사용자 숙달 NOT_VERIFIED. 다음: 제13장. 외부 배포 및 운영 확장.

## 현행 제13장 작성 기록

- [교안](chapters/13-deployment-and-operational-scaling.md) · [실습](labs/13-deployment-and-operational-scaling.md): 작성 완료.
- 오프라인 배포 준비 7/7 및 통합 회귀 8/8 PASS. 공식 평가 ID B7-1-E05, B7-1-E06, B7-1-E07, B7-1-E08, B7-1-E09, B7-1-E19, B7-1-E20, B7-1-E37, B7-1-E45, B7-1-E46, B7-1-E47. 기존 원문·추적표 유지.
- Docker 명령 미설치, 실제 Docker 빌드·서버 소켓·외부 AI·배포·URL·부하·사용자 인수 NOT_VERIFIED. 다음: 제14장. 팀 협업 결과 및 기술 문서.

## 현행 제14장 작성 기록

- [교안](chapters/14-team-collaboration-and-technical-documentation.md) · [실습](labs/14-team-collaboration-and-technical-documentation.md): 작성 완료.
- 신규 독립 검증 8/8 및 제12~13장 회귀 15/15 PASS. E39/E40 연결, 원문·추적표 보존.
- 실제 읽기 전용 GitHub 기준 main 201015c: 브랜치 1개(main), PR 0개, 커밋 24개(연결된 작성자 계정 1개), 문서/백업 외 별도 실행 소스 없음. 실제 팀원별 유의미한 커밋·PR 조건 미입증. 제14장 문서 커밋은 개인 개발 실적으로 자동 집계하지 않음.
- 실제 팀원·기여 검토·최종 제품 배치·외부 서비스·사용자 숙달 NOT_VERIFIED. 다음: 제15장. 최종 통합 시연과 제출 자료.

## 현행 제15장 작성 기록

- [교안](chapters/15-final-demo-and-deliverables.md) · [실습](labs/15-final-demo-and-deliverables.md): 작성 완료. 확정 15/15장 전체 교안·실습 문서 완료.
- 신규 실제 Chromium 오프라인 시연 8/8 및 기존 단위 회귀 23/23 PASS. 초기 대기 상태 시험의 시간 경쟁은 시험 도구만 보완하고 재시험. 공식 E46 연결, 원문·추적표 유지.
- 실제 외부 AI·외부 URL·제품 소스 배치·팀원별 실제 기여/PR·사용자 숙달·최종 인수 NOT_VERIFIED. 제14장 미입증 조건 유지.
- 다음: 실제 구현 및 검증·근거 확보(07), 평가 자료 최종화(08), 발표/포트폴리오(09), 사용자 독립 모의 평가 및 최종 인수(10). 추가 장 작성 없음.

## MISSION-DEV-20261212-01

2026-12-12 KST에 B7-1의 로컬 제품을 구현하고 검증했다. 검증 위치는 `/home/metastudy9997479/workspaces/codyssey-ai-team-tools-ai-chatbot`이다. 시작 시 로컬 `main`은 `2cca9743abc6548828bfd1dc9fa0e98f68ecfe37`이었고 미추적 `.venv/`가 있었다. `origin/main`에서 확인한 공식 문서 커밋 `21795810e672532b1e78f9bb3a176635efce6263`을 기준으로 `mission/b7-1-dev-20261212-01`을 생성했다.

- 단계 06에서 제12장 통합 실습의 인증·SQLite·문맥·비동기 어댑터를 재사용해 실행 진입점과 웹 화면을 제공했다. 로컬 기본은 `mock`이며 `live`는 승인된 제공자 설정이 필요하다. UI는 한국어, 서버는 단일 워커를 기준으로 한다. API·DB·실행·장애 대응은 [서비스 기술 문서](service.md)에 있다.
- 단계 07에서 실제 임시 SQLite, 제품의 HTTP 진입점, 모의 AI 전송, Chromium 루프백 요청을 시험했다. 운영 사용자 데이터와 유료 AI 호출을 사용하지 않았다.
- 단계 08에서 47개 문항의 제품 답변 요지·근거·미확인 범위를 아래에 기록했다. 로컬 PASS는 제품 구현 또는 격리 시험의 관측 결과다. 사용자 직접 설명과 재현, 운영 환경 시험 상태는 별도다.
- 제품 코드와 실행 문서를 검증한 커밋은 `ef3925ccda60aaf7470cb50c009b54076ec7a58b`이다. 코드·문서·시험은 이 Codex 세션에서 수행했다. 해당 Git 이력은 개인 학습 실적이나 팀 기여 증명에 포함하지 않는다.

### 실제 시험 명령 및 결과

Ubuntu 24.04.5 LTS, Python 3.12.3, SQLite 3.45.1, FastAPI 0.128.2, HTTPX 0.28.1, Uvicorn 0.40.0, Playwright 1.58.0, Chromium 145.0.7632.6을 사용했다. 제품 시험마다 임시 DB와 가상 계정을 생성했다.

| 시험과 실행 위치 | 실행 명령 | 관측 결과 |
|---|---|---|
| 제품 전체 · 저장소 루트 | `python -W error::ResourceWarning -m unittest discover -s tests -v` | PASS 16/16. TestClient 통합 12건과 실제 Chromium 루프백 4건. [API 시험](../tests/test_app.py) · [브라우저 시험](../tests/test_browser.py) |
| 제품 시작 · 저장소 루트에서 임시 DB를 지정 | `AI_MODE=mock CHAT_DB_PATH=<임시_DB> python -m uvicorn chatbot.app:create_app --factory --host 127.0.0.1 --port 0 --no-access-log` | PASS 1/1. 시작 로그의 임시 포트로 GET /·/readyz, 회원가입·로그인, 질문·기록 조회와 AI·DB 서버 이벤트를 확인했다. 시험 서버는 종료했다. |
| 제12~14장 회귀 · 문서에서 파일을 추출한 임시 폴더 | `python -W error::ResourceWarning -m unittest -v test_evidence_check test_deployment test_integrated` | PASS 23/23. 근거 도구 8건, 배포 준비 실습 7건, 통합 실습 8건. |
| 제15장 브라우저 회귀 · 같은 임시 폴더 | `python test_final_demo.py` | PASS 8/8 점검. 임시 사본의 Chromium 경로를 설치한 Headless Shell로 지정했다. 교안의 TestClient 연결 방식으로 재현했다. |
| 의존성 및 Git 제외 규칙 · 저장소 루트 | `python -m pip check` 및 `git check-ignore -v --non-matching .env .env.example .venv-b71/bin/python data/chatbot.sqlite3` | PASS. 의존성 오류 없음, 예시만 추적 대상이며 실제 .env, 로컬 DB 및 가상환경 제외. |

관리형 샌드박스에서 외부 패키지 DNS 조회와 루프백 소켓 생성이 차단됐고 인프로세스 HTTP 시험 일부는 대기 상태에 머물렀다. 승인된 시험 실행에서 같은 작업을 재검증했다. 완료된 제품·회귀 시험에서 FAIL은 0건이다.

### 필수 시험 ID별 근거

| 시험 ID | 상태 | 실제 근거 |
|---|---|---|
| B7-1-T01 | PASS | CLI와 Chromium에서 계정 생성, 질문, 답변, 기록 조회를 재현했다. |
| B7-1-T02 | NOT_VERIFIED | 저장소 링크, README, API·DB 구조와 실행 안내를 확인했다. 실제 팀 역할·개인별 작업 요약의 근거는 미확인이다. |
| B7-1-T03 | PASS | 실제 루프백 Chromium에서 질문과 답변이 같은 화면에 표시됐다. |
| B7-1-T04 | PASS | 미인증·유효하지 않은 세션의 401, 독립 세션과 사용자별 데이터 격리를 확인했다. |
| B7-1-T05 | PASS | 모의 전송에서 서버 인증 헤더, 최근 3쌍 문맥과 응답 형식을 확인했다. 실제 외부 AI 호출은 NOT_VERIFIED다. |
| B7-1-T06 | PASS | 임시 SQLite 기록과 사용자별 조회, UTC 시각 및 앱 재시작 후 보존을 확인했다. |
| B7-1-T07 | PASS | 입력 거부, 요청 ID별 이벤트, SQLite 쓰기 실패에서 대화·제출 매핑 롤백을 확인했다. |
| B7-1-T08 | PASS | AI 429·502·504 안내와 후속 정상 저장을 모의 전송에서 확인했다. |
| B7-1-T09 | NOT_VERIFIED | 루프백 실행은 확인했다. 외부 배포·HTTPS 접속·운영 URL은 별도 승인이 필요하다. |
| B7-1-T10 | PASS | 모의 키가 응답과 브라우저 스크립트에 포함되지 않았고 .env 제외 규칙을 확인했다. |
| B7-1-T11 | NOT_VERIFIED | Python/FastAPI/SQLite 및 작업 브랜치를 확인했다. 실제 팀 PR 병합·팀원별 유의미한 10회 커밋은 미입증이다. |

### 평가 ID별 제품 근거

코드·재현 명령은 [서비스 기술 문서](service.md), [API 시험](../tests/test_app.py), [브라우저 시험](../tests/test_browser.py)에 있다. 공식 질문 문구는 [평가 원문](evaluation/criteria.md)과 [추적표](evaluation/traceability.md)를 참조한다.

| 평가 ID | 로컬 상태 | 제품 답변 및 관측 근거 |
|---|---|---|
| B7-1-E01 | PASS | README의 학습자 시나리오를 CLI와 Chromium 제품 시험에서 회원가입부터 대화 조회까지 재현했다. |
| B7-1-E02 | PASS | 같은 화면에서 이전 질문을 이어 묻고 자신의 대화를 다시 조회했다. 사용자 시간 절감은 측정 전이다. |
| B7-1-E03 | NOT_VERIFIED | 공식 Python·FastAPI 스택과 권장 SQLite를 사용했다. 제품 의존성과 역할은 서비스 문서에서 확인할 수 있으며 타당성 구술 평가는 미실시다. |
| B7-1-E04 | NOT_VERIFIED | 단일 파일 SQLite와 서버형 DB를 비교할 수 있다. 제품의 실제 역할은 서비스 문서에 있고 비교 시험과 구술 평가는 미실시다. |
| B7-1-E05 | NOT_VERIFIED | 같은 사용자 요청은 직렬화되고 다른 사용자 요청은 대기 중에도 처리됐다. 동시 사용자 수와 처리량은 미측정이다. |
| B7-1-E06 | NOT_VERIFIED | AI 지연과 SQLite 쓰기 실패 시험에서 영향을 분리했다. 운영 환경의 병목 지점은 미측정이다. |
| B7-1-E07 | NOT_VERIFIED | 다중 워커에서는 공유 요청 제어와 DB 쓰기 경합을 검토해야 한다. 확장 구성의 동작은 미검증이다. |
| B7-1-E08 | PASS | HTML, 스크립트, CSS, 오류 응답에서 Cache-Control: no-store를 확인했다. |
| B7-1-E09 | NOT_VERIFIED | 제품은 매 요청에 no-store를 반환한다. CDN 무효화, 이전 페이지 버전, 실제 배포 갱신 경로는 미검증이다. |
| B7-1-E10 | PASS | 모의 제공자 장애·잘못된 응답 후 502, 실패 행 미저장, 정상 요청 복구를 확인했다. |
| B7-1-E11 | PASS | 제공자의 모의 429와 Retry-After 7초 전달을 확인했다. |
| B7-1-E12 | PASS | 기본 설정은 10초다. 0.5초 설정에서 대기 중인 모의 제공자 요청이 중단되어 504를 반환했다. |
| B7-1-E13 | PASS | 제공자 실패 시 자동 재호출 없이 한 번만 요청한 뒤 오류를 반환했다. 모의 모드는 별도로 설정한다. |
| B7-1-E14 | PASS | 격리 전송에서 제공자 URL·모델·서버 인증 헤더를 설정해 요청 형식을 확인했다. 후보 제공자의 운영 연동은 미검증이다. |
| B7-1-E15 | PASS | 요청 ID로 DB 쓰기 실패 로그와 복구 전후 응답을 확인했다. |
| B7-1-E16 | PASS | CLI 서버 출력에서 AI 시작·성공·저장 이벤트를 확인했고 API 시험에서 요청 ID로 JSON 이벤트를 연결했다. |
| B7-1-E17 | PASS | 정상 요청은 INFO, AI·DB 실패는 WARNING을 남긴다. 시험용 질문 내용은 운영 이벤트에 포함되지 않았다. |
| B7-1-E18 | PASS | SQLite 파일이 없을 때 준비 상태와 조회가 503을 반환했고 프로세스 상태는 200을 유지했다. |
| B7-1-E19 | NOT_VERIFIED | DB 파일 접근 불가와 쓰기 실패는 재현했다. 운영 서버 장애의 실제 원인과 영향 범위는 미확인이다. |
| B7-1-E20 | PASS | DB 준비 상태와 저장 실패를 관찰하고 시험용 장애를 제거한 뒤 정상 조회와 저장을 재확인했다. |
| B7-1-E21 | PASS | 해시된 자격 증명, 토큰 확인, 미인증 401, 사용자별 대화 격리를 확인했다. |
| B7-1-E22 | PASS | 두 세션을 발급하고 하나를 폐기해도 다른 세션이 유지되는 것을 확인했다. 만료된 세션은 401이었다. |
| B7-1-E23 | PASS | 공백·길이 초과·추가 사용자 ID 입력은 422였다. 브라우저에서 입력이 일반 텍스트로 표시됐다. |
| B7-1-E24 | NOT_VERIFIED | 제품은 쿠키 대신 Bearer 세션을 사용하고 변경된 토큰을 401로 처리했다. 쿠키 위변조는 제11장 실습의 별도 주제다. |
| B7-1-E25 | PASS | Chromium에서 대기 안내와 전송 버튼 비활성화를 관찰했다. |
| B7-1-E26 | PASS | Chromium에서 타임아웃 안내와 API 응답의 요청 ID 일치를 관찰했다. |
| B7-1-E27 | PASS | Chromium에서 서버 저장 후 응답을 끊고 연결 안내와 질문 보존을 관찰했다. |
| B7-1-E28 | PASS | 응답을 잃은 질문을 같은 제출 ID로 다시 보내도 대화 행과 AI 호출은 각 한 번이었다. DB 미저장 시 재호출할 수 있다. |
| B7-1-E29 | PASS | 375px 화면에서 가로 넘침 여부와 가입·대화·시각·오류 안내 흐름을 확인했다. 사용성 조사는 미실시다. |
| B7-1-E30 | PASS | 같은 화면에서 입력·답변·개인별 기록 흐름을 재현했다. 사용성 조사는 미실시다. |
| B7-1-E31 | NOT_VERIFIED | 화면 요소와 대기·복구 경험의 차이를 제품 사례로 설명할 수 있다. 사용자 구술 평가는 미실시다. |
| B7-1-E32 | NOT_VERIFIED | AI 응답 대기에는 await, SQLite에는 스레드 풀을 사용했다. 키워드의 의미에 대한 사용자 구술 평가는 미실시다. |
| B7-1-E33 | NOT_VERIFIED | 모의 요청이 대기하는 동안 다른 계정 요청을 처리했다. 비동기 원리에 대한 사용자 구술 평가는 미실시다. |
| B7-1-E34 | NOT_VERIFIED | 동시 요청 시험이 비동기 대기의 동작을 보여 준다. 이벤트 루프 설명에 대한 사용자 구술 평가는 미실시다. |
| B7-1-E35 | NOT_VERIFIED | 레이블, 상태 알림과 키보드 이동 일부를 확인했다. 전체 웹 표준·접근성 적합성 검사는 미실시다. |
| B7-1-E36 | PASS | Chromium에서 Tab·Shift+Tab으로 가입·로그인·전송·조회·로그아웃에 포커스가 이동했다. |
| B7-1-E37 | PASS | HTML에서 오픈그래프 제목·설명·유형과 파비콘을 확인했다. 공개 URL의 공유 미리보기는 미확인이다. |
| B7-1-E38 | NOT_VERIFIED | 현재 화면은 HTML lang=ko와 한국어 날짜 표기를 사용한다. 언어 변경 기능과 다국어 검증은 미실시다. |
| B7-1-E39 | NOT_VERIFIED | README와 서비스 문서가 코드 위치와 실행 진입점을 제시한다. 다른 개발자의 검토는 미확인이다. |
| B7-1-E40 | NOT_VERIFIED | 명세·모의 실행·시험 명령이 있다. 새로운 작업자의 독립 수정과 재현 시간은 미측정이다. |
| B7-1-E41 | PASS | HTTP·인증·저장소·제공자·UI의 코드 경계를 확인하고 시험에서 제공자 전송만 교체했다. |
| B7-1-E42 | PASS | 답변 표시·기록 조회·저장 응답 재사용 경로에서 불필요한 제공자 호출이 발생하지 않는 것을 확인했다. |
| B7-1-E43 | PASS | 최근 세 쌍과 글자 예산을 모의 입력으로 확인했다. 실제 LLM 답변이 향상됐는지는 미측정이다. |
| B7-1-E44 | NOT_VERIFIED | 모의 문맥 회귀 시험의 기준은 과거 질문 포함 여부다. 제공자 응답의 정량·정성 품질 평가는 미실시다. |
| B7-1-E45 | NOT_VERIFIED | 컨테이너와 VM 비교는 제13장 교안에 있다. 컨테이너 빌드와 사용자 구술 평가는 미실시다. |
| B7-1-E46 | PASS | 서비스 문서 구성도의 브라우저·인증·모의 AI·저장·조회 경로를 CLI와 Chromium에서 확인했다. |
| B7-1-E47 | PASS | SQLite 기록의 UTC 오프셋과 UTC 로그를 확인했다. UI는 기기 시간대를 사용하며 여러 시간대의 브라우저 비교는 미실시다. |

### 남은 검증

- 실제 AI 호출, 성능 및 답변 품질, 외부 배포와 외부 접속은 승인과 실측 근거 확보 전까지 NOT_VERIFIED다.
- 실제 팀 역할·개인별 작업·PR 병합과 팀원별 유의미한 커밋 10회 요건은 확인할 수 있는 팀 기록이 필요하다.
- 사용자 환경의 설치·재현, 접근성 전체 적합성, 구술 설명·리허설·최종 인수는 미실시다. 키보드와 모바일 확인은 위 Chromium 시험 범위에 한한다.

## MISSION-NEXT-20261212-02

2026-12-12 KST. 저장소 `/home/metastudy9997479/workspaces/codyssey-ai-team-tools-ai-chatbot`에서 직전 작업 브랜치 `mission/b7-1-dev-20261212-01`의 `369f73e702f9f09a0a2817c07a4ae88549725f47`를 기준으로 작업했다. 시작할 때 로컬 추적 파일 변경이 없었고 GitHub의 같은 브랜치 SHA를 읽기 전용으로 대조했다. 후속 시험을 실행한 제품 커밋은 `ef81d2cdc0f47e225933b72eaf93e3a118214556`이다.

- 단계 06에서 기존 인증·DB·UI를 유지하고 AI 제공자 설정을 시작 시 검증하도록 보완했다. 모의 제공자에서 429의 날짜 형식 대기를 초로 전달하고 실패 응답의 경과 시간을 요청 ID와 함께 남긴다. README에 공식 미션에서 요구하는 환경 변수 이름을 명시했다.
- 단계 07에서 아래 명령으로 **19 PASS, 0 FAIL**을 관측했다. API·설정 13건, 실제 로컬 Chromium 4건, 모의 제공자에 대한 실제 로컬 HTTPS 2건이다. 직전 지시의 시험 건수는 이번 집계에 포함하지 않았다.
- 단계 08에서 제품 근거를 [평가 근거](evaluation/evidence.md), [재현 절차](evaluation/reproduction.md), [추적표](evaluation/traceability.md)와 연결했다. 공식 질문의 추가나 변경 없이 15장·47개 평가 ID를 유지했다.

```bash
timeout 60s env PLAYWRIGHT_BROWSERS_PATH=/tmp/b7-1-mission-20261212.MDoU55/browsers   B71_EVIDENCE_DIR=docs/evidence   /tmp/b7-1-mission-20261212.MDoU55/venv/bin/python   -W error::ResourceWarning -m unittest discover -s tests -v
```

실행 환경, 관측 결과, 평가 ID별 상세 근거는 [검증 기록](evidence/mission-next-20261212-02.md)에 있다. [Chromium 시연 PNG](evidence/mission-next-20261212-02-browser.png)는 시험용 가상 계정으로 캡처했다.

### 후속 평가 상태

| 상태 | 평가 ID 접미사 |
|---|---|
| PASS (로컬·모의) 29/47 | E01, E02, E08, E10–E18, E20–E23, E25–E30, E36, E37, E41–E43, E46, E47 |
| NOT_VERIFIED 18/47 | E03–E07, E09, E19, E24, E31–E35, E38–E40, E44, E45 |

기존 [47개 개별 근거](#평가-id별-제품-근거)를 유지했다. 새 관측은 [평가 ID별 새 근거](evidence/mission-next-20261212-02.md#평가-id별-새-근거)에서 확인할 수 있다. 필수 시험 T05·T08의 전송 및 장애 증거는 로컬 모의 제공자까지의 결과다. T02의 환경 변수 문서 요건은 확인했고, 기술 문서의 실제 팀 역할·개인별 작업 요건은 NOT_VERIFIED다.

### 남은 필수 업무

- T05의 실제 외부 AI 호출과 응답, T09의 외부 배포와 평가 시점 접속을 승인된 환경에서 확인해야 한다. 이 실행에는 유료 API와 외부 배포 승인이 없었다.
- T02·T11의 실제 팀 역할, 개인별 작업, PR 병합 및 팀원별 유의미한 커밋 10회는 입증할 협업 이력이 필요하다.
- 사용자 환경 설치·재현 및 직접 설명, 실제 모델 답변 품질과 운영 부하 검증은 NOT_VERIFIED다. 단계 07·08은 IN_PROGRESS다.

## MISSION-FINAL-PREP-20261212-03

2026-12-12 KST에 `mission/b7-1-dev-20261212-01`의 로컬·GitHub HEAD `d7431e66e36452028d6c220d286bc48eb3e0794c`와 깨끗한 추적 파일 상태를 확인하고 시작했다. 실행과 시험의 근거가 되는 제품 버전은 `ef81d2cdc0f47e225933b72eaf93e3a118214556`이다. 이번 작업에는 제품 코드 변경과 제품 시험 재실행이 없다.

| 단계 | 이번에 작성한 자료 | 상태 |
|---|---|---|
| 08 | [제품 기준 답변·설명·근거·재현 47개](evaluation/product-review.md), [추적표](evaluation/traceability.md), [평가 현장 진입점](evaluation/EVALUATION_GUIDE.md), [외부 검증 조건](evaluation/external-verification.md) | 문항 연결 47/47 완료. 실제 외부·팀 조건이 남아 단계 전체는 IN_PROGRESS |
| 09 | [슬라이드 원고](presentation/slides.md), [대본](presentation/script.md), [시연](presentation/demo.md), [포트폴리오](presentation/portfolio.md), README 진입 링크 | 문서 제작 DONE. 실제 발표는 미실시 |
| 10 | [기존 평가 문항을 활용한 질문과 재현 체크리스트](evaluation/learner-rehearsal.md) | 준비 자료 완료. 직접 재현·모의 평가·최종 인수 미실시로 IN_PROGRESS |

### 시험과 증거

| 범위 | 실행 명령 및 결과 |
|---|---|
| 제품 시험 · 직전 2026-12-12 실행 | `python -W error::ResourceWarning -m unittest discover -s tests -v`에 당시 Chromium 경로와 캡처 경로를 지정했다. **19 PASS, 0 FAIL**을 유지한다. [실행 명령 전문·로그](evidence/mission-next-20261212-02.md#실행과-결과) · [실제 Chromium 캡처](evidence/mission-next-20261212-02-browser.png) |
| 이번 문서 점검 | `git diff --check`와 Python 정적 검사 최종 PASS. 추가 로컬 링크·앵커 192개, 47개 질문의 원문·순서·상태, 10개 슬라이드와 대본 시각, 공식 질문 11개와 체크 항목 7개, 제품 코드·교안·기존 캡처 체크섬 보존을 확인했다. |
| 평가 집계 · 기존 기술 검증 유지 | 로컬·모의 PASS **29/47**, NOT_VERIFIED **18/47**. [평가 추적표](evaluation/traceability.md#평가-문항별-추적-원문-순서)에서 각 ID의 시험 상태를 확인한다. 공식 평가와 사용자 이해도는 미시험이다. |

### 미검증 조건과 필요한 승인

- **T05·T09** 승인된 실제 API 제공자·모델, 호출 수와 비용 상한, 외부 배포 대상과 평가자 공개 범위가 확인되지 않았다. 허용된 제품 환경 이름은 현재 세션에서 설정되지 않았고 저장소에 `.env`가 없었다. 실제 호출과 배포는 NOT_VERIFIED다.
- **T02·T11** GitHub의 저장소 병합 PR 읽기 전용 조회 결과가 0건이고, 팀 명단 및 역할·개인별 작업 근거가 제공되지 않았다. 실제 팀 기여와 팀원별 유의미한 10회 커밋은 NOT_VERIFIED다.
- 사용자 조치 한 건은 **대상과 범위를 정리한 승인 기록 공유**다. 비밀값을 제외하고 제공자·모델, 비용·호출 한도, 비밀 저장소 참조, 배포 대상과 공개 범위, 실제 팀 증거 링크를 기재한다. [승인과 실행 절차](evaluation/external-verification.md#사용자에게-필요한-승인-기록)

## MISSION-CLOSEOUT-20261212-04

2026-12-12 KST. 시작할 때 로컬과 GitHub의 `mission/b7-1-dev-20261212-01` SHA가 `8d507f816ee82ed94ce76ce06bb60e1332890bce`로 같았고 추적 파일 변경이 없었다. 동일 작업 ID의 기존 실행 기록이 없음을 확인했다. 외부 검증의 승인 조건, 비용 통제, 실행·판정·중단·복구 절차는 [외부 검증 문서](evaluation/external-verification.md)에 정리했다.

| 항목 | 이번 읽기 전용 점검 | 남은 상태 |
|---|---|---|
| T05 실제 외부 AI | 환경 변수 7개의 이름과 값 존재 여부, `.env.example`, 설정 로더와 HTTPS 어댑터를 확인했다. 세션에 해당 설정값이 없고 저장소에 `.env`가 없었다. | 승인된 제공자·모델·계정, 호출·비용 상한과 차단 수단, 비밀 저장소 참조 미확인. 실행 BLOCKED · 결과 NOT_VERIFIED |
| T09 외부 배포 | 제품 실행 진입점, 의존성, SQLite·상태 경로와 제13장 모의 Docker 예제를 확인했다. 추적된 제품 배포 선언은 없다. | 승인된 배포 대상·릴리스·공개 범위·저장 위치·복구 경로 미확인. 실행 BLOCKED · 결과 NOT_VERIFIED |
| T02·T11 실제 협업 | GitHub REST API에서 전체 PR 0건, 병합 0건을 관측했다. 기준 SHA에서 `origin/main`의 26개, 작업 브랜치의 31개 커밋 이력과 교안의 역할 예제를 확인했다. | 실제 명단·역할·개인별 작업·PR 병합·팀원별 유의미한 10회 커밋 근거는 NOT_VERIFIED. 작성자 메타데이터와 이 작업의 AI 기여는 사람의 기여로 집계하지 않았다. |

문서 변경은 `docs/evaluation/external-verification.md`와 `docs/progress.md`다. 유료 AI, 자원 생성, 외부 배포, 공개 URL 변경 명령은 실행하지 않았다. 기존 15장·평가 ID 47개·제품 코드와 [19 PASS / 0 FAIL 로컬 시험](evidence/mission-next-20261212-02.md)을 유지했다. 제품 시험은 재실행하지 않았다.

`git diff --check`, Python의 공식 문서·제품·증거 파일 보존 검사와 Markdown 링크 9개·미승인 체크 항목 8개 확인, `bash -n`의 셸 예제 2개 구문 검사는 PASS였다. 예제 명령은 실행하지 않았다. 사용자에게 필요한 정보는 [하나의 승인 기록과 실제 팀 증빙 링크](evaluation/external-verification.md#사용자에게-필요한-승인-기록)로 정리했다.


## MISSION-RAILWAY-EXTERNAL-20261212

- Railway staging `b7-1-chatbot` 배포 `020daee6-dbc1-4be9-8886-9626e349c866` SUCCESS. 제품 커밋 `102e8c14a66d2bcaf23f19ae8a2fd47dee184572` 고정.
- 최초 SQLite 권한 오류를 저장 폴더 권한 초기화와 UID 10001 전환으로 해결했다. `/readyz` HTTP 200, CPU 0.5 vCPU, 메모리 500MB, 영구 볼륨 500MB, 절전 설정 확인.
- [외부 HTTPS](https://b7-1-chatbot-staging.up.railway.app/)에서 [외부 시험 6/6 PASS](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/actions/runs/48941820901), 2026-12-12 15:29 KST. 계정 두 개와 모의 대화 두 건, 인증/로그아웃/격리/조회 확인. 실제 AI는 미호출. Railway 재시작 후 영구 데이터 재조회와 평가자 접속은 미검증(컨테이너 CI 재시작 검증은 별도 PASS).
- PR #1 실제 병합은 확인했으나 AI 작업 기록을 인간 팀 기여로 계산하지 않는다. 실제 팀원별 10회 커밋 및 공식 평가 미확인. T05 및 T02/T11 전체는 미검증 유지. T09 외부 접속·모의 기능은 검증 완료; 전체 최종 평가 인수와 구분한다. 단계 06~08은 IN_PROGRESS 유지.


## MISSION-LIVE-AI-20261212

- [실제 OpenAI API 격리 시험](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/actions/runs/48942599405) SUCCESS. GPT-6 Luna 실제 호출 2/2, 질문 문맥과 대화 2건 저장, 세 번째 호출 차단. 입력 111, 출력 24, 합계 135토큰. 실제 청구 금액 미확인.
- T05 격리 실연동 근거 확보. 공개 Railway 서비스는 mock 상태 유지. 실제 팀 역할/팀원별 커밋 및 사용자 최종 인수 미확인으로 단계 06~08 완료 판정은 보류한다.


## MISSION-GUARDED-DEPLOY-20261212

- [PR #2](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/pull/2) 병합, SHA `723d2a1d03b5c4a9128e07a97dab894904bf2edd`. 시험 SHA `650990eb40e90c190e4974363b1fa8da955a552e`와 비교 시 진행 문서만 변경. [CI](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/actions/runs/48943931232) 신규 4/4, 기존 API 13/13, 모의 probe 3/3 PASS.
- Railway 배포 `5dec0a88-ba1a-47c5-ae00-a8db3f2577a8` SUCCESS, 기존 볼륨 유지, UID 10001, `/readyz` 200 (2026-12-12 15:56 KST). 별도 DB 백업 미생성. 운영 모드는 mock, 실제 AI 키 미등록. 이 릴리스의 외부 전체 기능 재시험은 미실시.
- live 전환 조건: 전용 API 키를 Railway 비밀 변수 `AI_API_KEY`로 등록, 실제 승인 계정의 숫자 ID 확인, 누적 호출 상한 및 비용 범위 승인. `AI_MODE=live`, `AI_API_URL=https://api.openai.com/v1/chat/completions`, `AI_MODEL=gpt-6-luna`, `AI_LIVE_APPROVED=YES`, `AI_LIVE_MAX_CALLS`, `AI_LIVE_USER_IDS` 필요. 공개 가입자의 실제 호출 차단, 모의 모드 복귀 가능. 누적 상한은 데이터베이스 유지에 의존하며 지출액 자체의 절대 상한은 아니다. 실제 유료 호출 미실시.


## MISSION-ACCOUNT-ADMIN-LIVE-20261212

- [PR #3](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/pull/3) 병합 `0a6aff1a8429418e085ea33abed00d454ba401f1`. [CI](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/actions/runs/48950677506) API 20/20, 격리 모의 probe 3/3, Chromium 통합 1/1 성공. 회원가입 분리, 내 정보 및 ID 표시, 일회성 최초 관리자 등록, DB 기반 회원 승인·해제와 상한 내 누적 호출 한도 관리 구현.
- Railway 신규 회원 기능 배포 `7fa0c09f-7468-4631-9a47-9284448a7a19` SUCCESS. 2026-12-12 17:21 KST 실제 외부 가입 201, 로그인 200, 내 정보 200, 모의 질문 및 DB 저장 두 건 200 확인. 개인 식별정보와 비밀값은 기록하지 않는다.
- Railway 실제 AI 운영 설정 배포 `6b814349-0201-4669-b980-e0074b9b7267` SUCCESS (17:26 KST), 기존 볼륨/도메인 유지, `/readyz` 200, 관리자 관리 모드, 누적 호출 20회 상한, 출력 최대 256토큰. 키 값은 읽거나 기록하지 않았다. 관리자 등록 및 승인 이후에만 실제 AI 요청 허용.
- 최신 배포 로그에는 아직 관리자 등록, 승인 및 실제 AI 웹 호출 기록이 없다. 최초 관리자 등록은 사용자 본인 로그인 후 설정 코드를 입력해야 한다. 등록 확인 후 설정 코드를 제거한다. 기존 격리 실제 API 2/2 PASS와 공개 웹 실제 호출 검증을 구분한다. 실제 팀 협업 및 최종 평가 미확인. 관리 단계 진행률은 기존 판정 유지.


## MISSION-LIVE-WEB-CLOSEOUT-20261212

- 2026-12-12 17:30~17:32 KST 실제 웹 관리자 등록, 회원 승인 및 전체 누적 호출 한도 20회 설정 성공. 실제 웹 AI 요청 `22d67d4e6e3e4ebcbb8fbccc86362748`: ai_call_start → ai_call_success(약 1.97초) → db_save_success → HTTP 200. 기존 격리 T05 실제 API 2/2 PASS와 별개로 사용자 웹 실연동 성공 확인. 응답 내용과 비밀값은 기록하지 않음.
- 8개 핵심 운영 항목(회원가입, 로그인, ID, 관리자 등록, 회원 관리, 한도 설정, AI 승인, 실제 웹 AI 응답/저장) 8/8 PASS. 공식 전체 평가 47개 및 실제 팀 협업 판정과 구분.
- 사용 완료된 최초 관리자 설정 토큰을 빈 값으로 비활성화한 재배포 `1f3e0873-5602-4b51-9717-af900929b002` SUCCESS, 17:35 KST `/readyz` 200, 기존 볼륨 유지. 배포 SHA `ee944ca71a5f29be5340b05b28f61bcf3eace336`는 기존 검증 제품 SHA와 진행 문서만 다름. 사용자 권한/누적 한도 변경 없음. 재배포 이후 로그인 및 실제 AI 재호출은 미실시. 추가 유료 호출 없음.
- 시험용 계정 포함 관리자 승인 4건 관측. 필요 없는 계정의 실제 AI 승인은 관리자가 해제하도록 권장. 팀별 실제 기여와 학습자 최종 평가 및 인수는 여전히 미확인. 기존 공식 관리 단계 집계는 재판정 전 유지.


## 실제 웹사이트 검토 및 오류 보완 — 2026-12-13 KST

- 별도 개발 브랜치 `fix/b71-live-web-review-20261213`, [PR #27](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/pull/27). 제품 기준 `5593b6b`, 수정 코드 `de2e55c`, 점주 시험 대기 보완을 포함한 검증 후보 `39a6479`.
- 실제 클라우드 브라우저에서 관리자 메뉴 및 고객 화면을 직접 확인했다. 메뉴 초점·초기 대화 위치·한국 시간 표시를 재현하고 수정했다. 로그인 후 화면 조회 장애의 복구도 격리 환경에서 재현·수정했다.
- 관련 시험 **69/69 PASS**: 기존 업무 회귀 53 + 신규/시각/키보드 16. 세 역할 PC·모바일 6장 육안 확인. 코드 수정 및 격리 검증 DONE. [상세 근거·재현·제한](evidence/b71-live-web-review-20261213.md).
- 실제 등록 매장이 0개라 점주 실제 접속 검증은 BLOCKED. 운영 권한·매장/회원·대화·업무 데이터, `AI_MODE=mock`, 자동 배포 차단을 유지했다. 유료 AI 호출 0회.
- 제품 병합·Railway 재배포·수정 버전의 실제 사이트 검증은 미실행, 별도 승인 대기. 기존 완료 미션·교안·평가 상태를 변경하거나 독립 검증을 반복하지 않았다.

### 사용자 승인 후 실제 배포 및 종료 — 2026-12-13 16:44 KST

- 위 승인 대기와 점주 BLOCKED 해소. 사용자 승인에 따라 [PR #27](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/pull/27)을 제품 브랜치에 병합했다. 병합 `f36ee2252b2c8b326005d382a5ae744d4807e8c4`, 검토 head와 파일 차이 0개.
- 같은 SHA의 Railway 수동 배포 `6418c765-80e6-4157-a490-5a34f1d5d4ec` SUCCESS. `AI_MODE=mock`, 자동 배포 차단 `["**","!**"]`, 기존 영구 볼륨·단일 워커·권한·한도 유지.
- 시험용 고객 #6·점주 #7 및 명시적인 시험 매장 #1 생성. 세 역할 실제 로그인, 메뉴·FAQ, 공유 동의/문맥 분리, 모의 상담 3건, 예약 접수·취소, 주문 승인·완료와 고객 반영, 대시보드 집계 확인. 기존 관리자 개인 대화 7건 보존 및 최신 기록 위치·한국 시간 표시 PASS.
- 신규 시험 계정에 실제 AI 승인 없음, 기존 실제 AI 호출 누계 9회 유지, 추가 유료 호출 0회. 시험 비밀번호는 공개 저장소에 기록하지 않았다. 기존 운영 데이터의 전체 행 단위 대조를 수행한 것으로 표현하지 않는다.
- **이번 요청 범위 DONE.** 상세 결과·실제 PC 및 격리 모바일 검증 범위는 [검증 기록](evidence/b71-live-web-review-20261213.md#사용자-승인-후-실제-배포검증-완료--2026-12-13-16291644-kst)에 있다. 완료된 69개 시험을 다시 실행하거나 후속 기능을 자동 추가하지 않고 종료한다.

## 사용자 추가 요청 — 네 역할의 가입 및 회원 관리 (2026-12-13 KST)

- 별도 개발 브랜치 `feat/b71-membership-roles-20261213`, [PR #28](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/pull/28). 기존 제품 기준 `adf3239`에서 분리했다. 종전 실제 사이트 검증 DONE을 재개한 것이 아니라 사용자가 추가한 역할·가입 요구사항이다.
- 고객·점주·시스템 관리자 가입을 분리하고 고객→해당 점주, 점주→시스템 관리자, 시스템 관리자→최고관리자의 가입 승인, 대기·반려·정지 접근 차단, 검색·필터·정보 수정·정지·복구·변경 이력과 내 정보·유형/가입 매장 변경 신청을 구현했다. 최고관리자 공개 가입·기존 관리자 자동 승격은 없다.
- 파랑·초록·보라·주황 역할 화면을 구현했다. `고객`, `점주`, `시스템`, `최고관리자`와 공통 비밀번호는 보호된 **격리 mock 시연**에서만 생성한다. 일반 가입 12자 이상 조건과 기존 실제 AI 승인을 별도로 유지했다.
- 로컬 API·권한·기존 자료 보존·시연 보호 시험 16/16, 추가 기존 API 회귀 6/6 PASS. 최초 Chromium 후보 `99fd945`에서 신규 화면 5/5와 기존 시각·키보드 회귀 16/16 PASS, 네 역할 PC/휴대전화 캡처를 육안 확인했다. 신규 화면 시험 [실행 기록](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/actions/runs/49087284629).
- 기존 업무 회귀에서 가입 정보 조회 중 회원가입 버튼을 일시 비활성화하여 탭 키 이동이 빠지는 문제가 재현됐다. 기존 키보드 시험을 변경하지 않고 버튼의 초점 순서를 유지하도록 수정했다. 다른 매장으로 변경할 고객 신청의 새 점주 목록 표시와 응답 저장 직전 매장 권한 재검사도 검증했다.
- 최종 후보의 자동 시험 결과·정확한 코드 SHA·화면 증거는 [PR 검사](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/pull/28/checks)를 정본으로 확인한다. 구현과 [운영 적용·시연 절차](membership-roles.md)를 함께 검토한다.
- 운영 반영은 별도 승인 대상이다. 이 개발에서 제품 브랜치 병합, 보호된 운영자 등록, 운영 정책 활성화, Railway 재배포 및 공개 사이트 신규 기능 검증은 수행하지 않았다. 기존 운영 데이터·`AI_MODE=mock`·자동 배포 차단을 유지했고 유료 AI 호출은 0회다. 매장을 소유한 점주의 유형 변경은 소유권 정리 없이는 허용하지 않는다.

### 네 역할 운영 적용 승인 후 완료 — 2026-12-13 KST

- 위 운영 승인 대기 해소. 사용자 승인에 따라 PR #28을 `b8680915ba60f7088e4f118ec80d30630bf046cc`로 병합하고 해당 커밋의 Railway 수동 배포 `4e39a0ae-d10c-4d85-babb-cea84c51dba1` **SUCCESS**를 확인했다. 검증 후보와 병합 결과의 파일 차이 0개.
- 플랫폼 백업은 현 요금제에서 미지원이므로 DB 자체의 일관된 백업 파일을 기존 볼륨에 보관했다. 초기 등록 전후 기존 13개 표의 데이터 요약 해시 일치, 기존 회원 7명·대화 20건·매장 1개·AI 승인 4건·실제 호출 9회 보존을 확인했다. 별도 볼륨·외부 보관소 백업을 확보한 것은 아니다.
- 최고관리자 #8을 보호된 방식으로 새로 등록했다. 시스템 관리자 #9·점주 #10·고객 #11과 시험 매장 #2로 실제 단계별 승인·접근 차단·회원 수정·이용 정지·복구를 확인했다. 실제 서버 요청 28개 PASS. 네 역할 실제 클라우드 브라우저 로그인·색상·관리 범위·별도 AI 승인·변경 이력·고객 정보 수정·모의 상담 저장 확인.
- `AI_MODE=mock`, 자동 배포 차단, 영구 볼륨·단일 워커·UID·원래 시작 명령을 유지했다. 초기 등록용 임시 비밀번호 설정 값은 비웠고, 새 회원의 실제 AI 사용을 승인하지 않았다. 추가 유료 AI 호출 0회.
- **이번 추가 요청 범위 DONE.** [운영 적용·복구 지점·검증 근거와 제한](evidence/b71-membership-live-20261213.md). 이전 완료 범위를 다시 시험하거나 후속 기능을 자동으로 추가하지 않고 종료한다.

## 사용자 추가 요청 — API 목록 화면 (2026-12-13 KST)

- 사용자가 승인한 [API 목록 기획](api-catalog-plan.md)을 별도 브랜치 `feat/b71-api-catalog-20261213`에서 구현한다. 이전 회원 기능의 완료 상태와 운영 자료는 유지한다.
- OpenAPI에서 실제 경로·요청 방식·입력 형식을 읽고 한국어 기능·권한·범위·오류·합성 예시를 보완했다. 문서 조회 API 한 개를 포함해 34개 기능·31개 주소·6개 업무를 자동 집계한다. 이전 초기 관리자 등록은 현재 정책에서 미사용으로 표시하며 미래 미등록 설명은 보완 필요로 구분한다.
- 승인된 시스템 관리자·최고관리자만 서버에서 열람을 허용한다. 기존 메뉴와 테마에 연결하고 검색·다중 필터·접기/펼치기·상세·복사·바로가기 로그인 복귀, 모바일 상세 및 초점 복귀, 오류 재시도·권한 변경 시 초기화를 구현했다. 업무 실행 기능은 추가하지 않았다.
- 로컬 신규 API 시험 6/6 PASS: 실제 명세 일치, 관리자 접근 제한, 운영 표 변경 및 AI 제공자 접근 없음, 비밀값 미포함, 신규 경로 자동 집계, 기존 정책 호환·세션 해제. 브라우저 및 관련 회귀의 최종 결과는 코드 검토 요청의 자동 검사 기록으로 확인한다. 격리 시험은 임시 DB와 모의 응답만 사용한다.
- 운영 데이터·AI_MODE=mock·자동 배포 차단을 유지했다. 제품 병합·수동 배포·공개 사이트 신규 화면 검증은 저장소의 승인 규칙에 따라 적용한다. 신규 고정 검증 범위가 통과하면 반복하지 않고 종료한다.

### API 목록 배포 승인 후 결과 — 2026-12-13 KST

- 사용자 배포 승인에 따라 PR #30을 `813e8bc03925b837a476274562647641265ae76f`로 병합했다. 시험 후보와 파일 차이 0개. 관련 자동 검사 8개 성공, 중복 제외 102/102 PASS.
- Railway 수동 배포 `b9e4a5a2-189c-4d55-9bf9-019377e02edb` **SUCCESS**. 실제 서버 확인 28항목 PASS: 두 관리자 목록 열람, 비회원·고객·점주 접근 차단, 34개 기능·31개 주소·6개 분류, 실제 OpenAPI 일치 및 JS·CSS 바이트 일치.
- 운영 집계·기존 네 QA 역할·모의 응답·기존 서비스 설정·볼륨·자동 배포 차단 유지. 실제 AI 누적 호출 9회 그대로이며 추가 유료 AI 호출 0회. 시험용 서버 세션을 모두 로그아웃했다.
- **배포 완료 / 실제 클라우드 브라우저 로그인 후 화면 확인 대기.** 새 공개 로그인 화면·바로가기는 확인했으나 비밀번호 보안 입력 기능의 이번 턴 미지원으로 새 관리자 화면의 실제 시각 검증은 완료 처리하지 않는다. [배포·검증 근거와 제한](evidence/b71-api-catalog-live-20261213.md).

## 사용자 추가 요청 — 로그인 유지·공통 왼쪽 메뉴 (2026-12-13 KST)

- 사용자 명시 승인: 수정·시험·배포·실제 사이트 확인. 별도 브랜치 `feat/b71-session-navigation-20261213`, 기준 제품 커밋 `3195fe8064366978ccb7bc27f7ba7611caae7cbb`.
- 임시 인증값 소실·고정 15분 만료·상세 화면 메뉴 소실·조회 오류 시 인증 초기화를 수정한다. 브라우저 보안 쿠키 복원, 실제 활동 기준 미사용 30분·최대 8시간, 5분 전 안내, 역할별 공통 메뉴 및 오류 복구를 구현한다. 기존 Bearer 인증·운영 데이터·모의 응답·자동 배포 차단을 보존한다.
- 구현·변경 범위와 적용 방법은 [로그인 유지와 공통 메뉴](session-navigation.md), 실제 시험 및 배포 여부는 이번 코드 검토 요청의 검사·운영 증거 기록을 정본으로 확인한다. 통과한 범위를 이유 없이 반복하지 않는다.

### 로그인 유지·공통 메뉴 실제 운영 완료 — 2026-12-13 KST

- PR #32와 실제 새 탭에서 발견한 역할 색상 보완 PR #33을 제품 브랜치에 병합했다. 최종 후보 `174e412e604bf83a94864fd76f9610ba11a7fe99`와 병합·배포 코드 `c75c5c6e97916008ca2955bf23f82405f5150aae`의 파일 차이는 0개다. 관련 자동 검사 9개 성공, 중복 제외 **118/118 PASS**.
- Railway 기존 서비스에 정확한 병합 코드를 수동 배포했다. 최종 배포 `520c6b2c-f615-4ed9-8e42-726eff34e67d` **SUCCESS**, 21:24 KST. 실제 서버 첫 배포 50항목·색상 보완 후 9항목 PASS. 회원 11명·매장 2곳·전체 회원 메타데이터·운영 집계 동일, 추가 유료 AI 호출 0회.
- 실제 클라우드 브라우저에서 최고관리자 로그인, 새로고침·새 탭·배포 이후 기존 쿠키 복원, 내 정보·회원관리·API 목록의 공통 메뉴 및 최종 역할 색상을 확인했다. 이전 API 배포 기록의 로그인 후 목록 화면 확인 대기 사항도 이번에 확인했다. 업무 데이터 저장·가입 승인·상담은 실행하지 않았다.
- `AI_MODE=mock`, 기존 설정·시작 명령·영구 볼륨·자동 배포 차단을 유지했다. 브라우저 미사용 30분·최대 8시간, 만료 5분 전 안내. 배포 전 구형 창은 새로고침 후 한 번 로그인한다. **승인 범위 완료·추가 반복 없이 종료**. [운영 검증 기록](evidence/b71-session-navigation-live-20261213.md).

## B71-EV22-20261217 — 평가 화면 22문항 보완

- 기준 제품 0b4b8f21, 공급된 평가 화면의 22개 문항 기준 자체 충족 19/22, EV02/12/22 부분 충족. 기존 공식 47개 내부 관리 집계는 변경하지 않는다.
- SQL 접근 분리 후보, 평가 문서/README 최신화 및 정확한 승인 경로 등록. 기존 원문·15장·API·DB·UI·AI 설정/볼륨 보호. 실제 AI 2회 사용자 승인, 후보 제품 병합·수동 배포·독립 검증은 별도 관문.
- [22문항·보완·시연 절차](evaluation/b71-22-item-readiness-20261217.md) · [작업 원장](../harness/records/B71-EV22-20261217.md). 후보 CI 결과는 PR에서 확인한다. 실제 운영 실응답·사람별 기여·공식 평가 완료를 아직 확정하지 않는다.
