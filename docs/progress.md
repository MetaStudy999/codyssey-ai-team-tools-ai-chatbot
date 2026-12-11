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
| 06 장별 실습 및 개발 | IN_PROGRESS | 실습 문서 15/15 작성 완료; 오프라인 시연 8/8 및 회귀 23/23 PASS; 실제 제품·배포·협업·인수 NOT_VERIFIED |
| 07 실제 검증 및 근거 확보 | NOT_VERIFIED | 시험 0건, 외부 접속 미확인 |
| 08 평가 대응 자료 최종 완성 | IN_PROGRESS | DRAFTED 47/47, 실제 증거·시연 미확인 |
| 09 발표 및 포트폴리오 제작 | TODO | 미작성 |
| 10 독립 모의 평가 및 최종 인수 | TODO | 사용자 수행 미실시 |

## 문서 표준화
초기 표준화 6종 반영 후 사용자 요청에 따라 AGENTS/README_TEMPLATE/README/mission-profile/progress 5종 갱신. 추적표·공식 원문·백업 유지. 실제 구현·실습·배포·팀원별 기여 및 PR 검증은 범위 밖. 다음 작업은 승인된 장 또는 요청 범위만 수행한다.

## 이전 이력
[표준화 전 진행 기록](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/d199861d5f1c7d75f678c28175bba7c4cab117f2/docs/progress.md). [기존 자료](../backup/).

## 평가 우선 적용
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
