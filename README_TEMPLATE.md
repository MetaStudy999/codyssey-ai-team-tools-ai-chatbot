# README 작성 공통 양식 V1.2.0

이 파일은 5개 미션 공통 양식이다. 아래 {{...}}는 미션별 값으로 교체한다. 실제 README에 미치환 토큰을 남기지 않는다. 20개 안내 항목과 미션별 신규 학습 목차는 구분한다. 과거 목차의 장 수와 순서에 구속되지 않고 공식 미션·평가를 학습 주제로 재구성한다. 미작성 자료에는 링크를 만들지 않고 상태를 표시한다. 공식 미션/평가 원문은 수정하지 않는다. 실제 구현·시험·학습자 숙달 여부를 구분한다. 평가 사전 설계를 교안·실습 앞에 수행하고 실제 근거는 개발 후 연결한다.

<!-- BEGIN README TEMPLATE -->
# {{TITLE}}

{{SUMMARY}}

> 현재 상태: 문서 표준화 완료 / 실제 구현·실행·평가 답변은 아래 진행 현황 참조. 목표 설계와 실측 성과를 구분한다.

**대상별 바로가기:** [AI 평가·전문가](docs/evaluation/EVALUATION_GUIDE.md) · [입문자](#13-장별-따라하기) · [개발자](#12-빠른-시작) · [발표·포트폴리오](#19-발표-및-포트폴리오) · [AI 운영 지침](AGENTS.md)

## 01. 프로젝트 소개
{{SUMMARY}}

## 02. 프로젝트 기본 정보
| 항목 | 내용 |
|---|---|
| 미션 | {{ID}} |
| 분야 | AI/SW 기초 · {{CATEGORY}} |
| 학습시간 | {{HOURS}}시간 (공식 기준, 실제 투입 시간 아님) |
| 학습 목차 | {{CHAPTERS}}장 |
| 필수/선택 | 필수 |
| 저장소 | {{URL}} |

[공식 미션](docs/mission.md) · [공통 양식](README_TEMPLATE.md) · [맞춤형 운영 전략](docs/mission-profile.md)

## 03. 문제 정의
{{PROBLEM}}

## 04. 학습 목표
{{GOALS}}

## 05. 구현 현황
{{STATUS}}

[10단계 진행 현황](docs/progress.md)

## 06. 핵심 기능
{{FEATURES}}

## 07. 기술 스택
{{STACK}}

## 08. 시스템 아키텍처
**목표 설계(실제 구현 아님):**

{{ARCH}}

## 09. 내부 동작 원리
{{FLOW}}

## 10. 프로젝트 구조
{{STRUCTURE}}

## 11. 개발환경
{{ENV}}

## 12. 빠른 시작
저장소 열기(기존 작업 폴더와 충돌하지 않는 위치에서 실행):

```bash
git clone {{URL}}.git
cd {{REPO}}
```

{{START}}

## 13. 장별 따라하기
공식 미션 및 평가항목을 근거로 새롭게 구성한 학습 목차이다. 과거 목차와 교안은 참고용으로 보존하며, 신규 장별 교안·실습은 별도 작성 및 검증한다. 공식 평가 문항 자체는 학습 목차에 넣지 않는다.

{{TOC}}

## 14. 실행 화면 및 시연
{{DEMO}}

## 15. 기능 시험 및 검증
{{TESTS}}

[요구사항·시험 추적표](docs/evaluation/traceability.md). 시험 계획과 실제 결과를 구분한다. 현재 실행 증거는 미확인 상태이며 수치·PASS를 임의로 기입하지 않는다.

## 16. 평가 준비
[공식 평가 원문](docs/evaluation/criteria.md) · [요구사항 및 평가 추적표](docs/evaluation/traceability.md) · [미션 요구사항](docs/mission.md)

{{EVAL}}

[실전 평가 안내](docs/evaluation/EVALUATION_GUIDE.md) · [답변 초안](docs/evaluation/answers.md) · [재현 계획](docs/evaluation/reproduction.md) · [근거 목록](docs/evaluation/evidence.md). 이론 초안과 실제 시험·사용자 수행을 구분한다. 공식 채점 방식 및 점수는 확인되지 않았다.

## 17. 트러블슈팅
{{TROUBLE}}

## 18. 한계 및 확장 방향
{{LIMIT}}

## 19. 발표 및 포트폴리오
{{PORTFOLIO}}

발표 슬라이드·대본 및 실제 리허설은 별도 수행한다. 심화 질문 초안은 평가 안내에서 확인한다. 공개 시 실제 개인 기여·AI 협업·검증 증거 및 교육 자료 재배포 권한을 구분해 기록한다.

## 20. 개발 이력 및 참고 자료
{{HISTORY}}

[Git 이력]({{URL}}/commits/main/) · [원본 백업](backup/) · [이전 목차 원본(참고)](backup/README.md) · [공통 운영 지침](AGENTS.md). 기술 선택 기록·라이선스·사용자 직접 수행 기록은 확인 후 반영한다.
<!-- END README TEMPLATE -->
