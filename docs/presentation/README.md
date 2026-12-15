# 미션 7-1 평가·슬라이드·발표 통합 안내 V1.0.0

- 기준일: 2026-12-15 (KST)
- 기준 제품 소스: [c6ea5984](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/commit/c6ea5984cf9f3cf745ee91aeef333926461d3230), 제품 브랜치 `mission/b7-1-dev-20261212-01`.
- 목적: 공식 미션, 15장 교안·실습, 설계, 구현, 시험 증거, 평가 ID별 답변, 슬라이드, 발표 대본, 시연·질의응답, 포트폴리오를 일관되게 연결한다.
- 상태: 진입점·연계 설계·발표 구성 제안. 이번 문서 작성은 신규 PPTX/PDF, 전체 평가 실사, 새로운 시험, 실제 학습자 리허설 및 공식 평가 완료가 아니다.

**데이터베이스 평가:** [ERD 평가 발표 목차 25개](erd-evaluation-outline.md) — [25개 항목 상세 평가 설명서](erd-evaluation-guide.md): 전체·업무별 ERD, 실제 함수/API·검증 증거·확장성 설명. 기존 발표 구성 및 공식 평가와 구분한다.

## 1. 어디서 무엇을 확인하는가

| 목적 | 실제 자료 경로 | 기준 및 주의 |
|---|---|---|
| 공식 미션 원문 | [미션](../mission.md) | 변경 금지 |
| 공식 평가 원문 | [평가 문항](../evaluation/criteria.md) | 순서·문구 보존 |
| 15장 교안·실습 | [README 목차](../../README.md#13-장별-따라하기) | 기존 장·절 유지 |
| 통합 설계·개발 | [설계 표준 V1.3.0](../engineering-design-standard.md) | 현행과 보완 계획 분리 |
| 실제 제품 및 실행 안내 | [제품 README](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/c6ea5984cf9f3cf745ee91aeef333926461d3230/README.md) · [서비스 기술 문서](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/c6ea5984cf9f3cf745ee91aeef333926461d3230/docs/service.md) | 제품 커밋 기준 |
| 사람·AI 지식 연결 | [업무·코드·DB·시험 인덱스](../knowledge/README.md) · [개선 계획](../engineering-improvement-plan.md) | 현행 대표 업무 관계 및 후속 변경 관문; 제품 실행 완료와 구분 |
| 평가 ID·추적 | [평가 안내](../evaluation/EVALUATION_GUIDE.md) · [제품 추적표](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/c6ea5984cf9f3cf745ee91aeef333926461d3230/docs/evaluation/traceability.md) | E01~E47은 내부 추적 단위; 공식 배점 아님 |
| 문항별 답변·재현 | [기존 제품 답변 47개](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/c6ea5984cf9f3cf745ee91aeef333926461d3230/docs/evaluation/product-review.md) · [평가 증거](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/c6ea5984cf9f3cf745ee91aeef333926461d3230/docs/evaluation/evidence.md) · [재현 문서](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/c6ea5984cf9f3cf745ee91aeef333926461d3230/docs/evaluation/reproduction.md) · [심화 질문](../evaluation/expert-qa.md) | 초기 근거 포함; 최신 기능·증거와 대조 후 사용 |
| 제품 변경 검증 | [PR #37](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/pull/37) · [제품 시험 목록](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/tree/c6ea5984cf9f3cf745ee91aeef333926461d3230/tests) · [제품 증거 목록](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/tree/c6ea5984cf9f3cf745ee91aeef333926461d3230/docs/evidence) · [하네스 기록](../../harness/RECORDS.md) | 시험 대상 버전·환경·범위 및 실제 결과 표시 |
| 초기 슬라이드 원고 | [slides.md](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/c6ea5984cf9f3cf745ee91aeef333926461d3230/docs/presentation/slides.md) | 초기 로컬/모의 검증 원고; 현행 발표용으로 자동 확정하지 않음 |
| 초기 발표 대본 | [script.md](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/c6ea5984cf9f3cf745ee91aeef333926461d3230/docs/presentation/script.md) | 7분 제안; 버전별 사실 갱신 필요 |
| 초기 실행 시연 | [demo.md](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/c6ea5984cf9f3cf745ee91aeef333926461d3230/docs/presentation/demo.md) | 과거 로컬 시연 절차; 현재 클라우드 우선 정책 준수 |
| 12월 13일 발표·시연 원고 | [B71-MCP-DEMO-20261213.md](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/6b43eb6ed8ec64164f42a994bbd64683b060b276/docs/presentation/B71-MCP-DEMO-20261213.md) | PR #26 당시 역사적 자료; 3역할·이전 DB·AI 설정/인증 설명을 최신 구현으로 단정 금지 |
| 평가 리허설 | [모의 평가 계획](../evaluation/rehearsal.md) · [학습자 구술·재현 체크리스트](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/c6ea5984cf9f3cf745ee91aeef333926461d3230/docs/evaluation/learner-rehearsal.md) | 실제 사용자 직접 수행 기록 필요 |
| 포트폴리오 | [portfolio.md](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/c6ea5984cf9f3cf745ee91aeef333926461d3230/docs/presentation/portfolio.md) | 초기 버전 요약; 실제 기여·검증 근거를 확정 후 갱신 |
| 완료 점검 | [공식 평가 준비 체크리스트](../evaluation/checklist.md) | 자료 작성과 사용자 실전 평가 완료를 구분 |

위 링크 중 제품 전용 문서는 기준 커밋에 고정한다. main에 없는 제품 자료를 상대 경로로 연결하여 깨진 링크를 만들지 않는다. 최신 제품 변경 시 해당 근거를 새 버전으로 갱신하되 이전 자료는 이력으로 유지한다.

## 2. 10장·7분 발표 구성 (조정 가능한 제안)

기존 10장·7분 제안을 재사용해 현재 서비스의 4개 역할과 기술·평가 연결을 보완한다. 공식 시간·슬라이드 수가 별도로 정해지면 그 기준을 따른다. S01~S10은 슬라이드 추적용 ID이며 15장 학습 교안과 공식 평가 문항을 대체하지 않는다.

| 슬라이드 | 시간 | 핵심 메시지·화면 | 평가 추적 ID | 근거 및 시연 연결 |
|---|---|---|---|---|
| S01 서비스 목적·사용자 가치 | 0:00~0:35 | 매장 상담 서비스가 해결하는 문제, 사용자별 가치 | E01~E02 | 미션·업무 흐름·기존 검증 화면 |
| S02 기술 선택 | 0:35~1:05 | Python·FastAPI·SQLite·웹 기술 및 대안 선정 근거 | E03~E04 | requirements.txt·ADR·기술 스택 |
| S03 전체 아키텍처·DB | 1:05~1:45 | 4역할→웹→API→DB·외부 AI, 데이터 관계·타임존·컨테이너 | E45~E47 | 실제 코드·DB 스키마·Dockerfile; 현행/목표 ERD 구분 |
| S04 계정·승인·보안 | 1:45~2:30 | 고객·점주·시스템·최고 관리자 승인 및 데이터 접근 범위 | E21~E24 | 회원·세션·인증 코드와 역할 격리 시험 |
| S05 화면·서비스 시연 | 2:30~3:20 | 고객 상담→점주 관리→시스템/최고 관리자, 오류 안내·접근성 | E25~E31, E35~E38 | 승인 디자인과 실제 화면 구분, 브라우저 시험·합성 시연 |
| S06 AI 챗봇 및 업무 데이터 | 3:20~4:00 | AI 요청, 문맥, 호출 한도, 저장·정보 보호 및 답변 품질 | E43~E44 | provider/store, 모의와 실제 호출 근거 구분 |
| S07 외부 의존성·장애·비동기 | 4:00~4:45 | 타임아웃·429·오류·로그·DB 장애와 복구, await 원리 | E10~E20, E32~E34 | 실제 시험 기록·요청 ID·안전한 장애 재현 |
| S08 확장성·레포·유지보수 | 4:45~5:35 | 현재 구조·병목 후보, src·테이블 개선 계획 및 검증 방안 | E05~E09, E39~E42 | CI/코드·실제 부하 근거 또는 미측정 표시; 목표 구조 별도 |
| S09 시험·평가 증거 | 5:35~6:20 | 검증된 시험 범위, 공식 평가 ID→코드→증거 추적 | E01~E47 참조 | 커밋·시험 환경·로그·기대/실제 결과, 미검증 명시 |
| S10 결론·질의응답 | 6:20~7:00 | 사용자 가치, 구현 한계와 개선 계획, 질문 대응 | 질문 ID별 | 평가 안내·심화 질문·포트폴리오 |

실제 시연에 걸리는 시간은 리허설로 조정한다. 7분 안에 네 역할의 전체 업무를 모두 재현할 수 있다고 보장하지 않는다. 대표 업무는 실시간으로, 나머지는 검증된 화면 또는 부록으로 설명한다. 추가 질의응답 시간은 공식 발표 절차에 맞춘다.

## 3. 47개 공식 평가 추적 ID → 슬라이드 → 근거

다음 표는 공식 문항의 원문을 재작성하지 않고 기존 ID 범위를 빠짐없이 연결한다. 각 ID는 기존 제품 답변 문서의 해당 앵커로 접근한다. 기존 답변은 초기 검증 기록도 포함하므로 최신 증거를 별도로 대조한다.

| 평가 분야 | 내부 추적 ID (각 문항 링크) | 발표 슬라이드 | 검증·시연 포인트 |
|---|---|---|---|
| 서비스 이해 | [E01](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/c6ea5984cf9f3cf745ee91aeef333926461d3230/docs/evaluation/product-review.md#b7-1-e01) · [E02](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/c6ea5984cf9f3cf745ee91aeef333926461d3230/docs/evaluation/product-review.md#b7-1-e02) | S01 | 문제·사용자 가치 및 서비스 시연 |
| 기술 스택 | [E03](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/c6ea5984cf9f3cf745ee91aeef333926461d3230/docs/evaluation/product-review.md#b7-1-e03) · [E04](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/c6ea5984cf9f3cf745ee91aeef333926461d3230/docs/evaluation/product-review.md#b7-1-e04) | S02 | 기술 선택·대안·실제 의존성 |
| 확장성 | [E05](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/c6ea5984cf9f3cf745ee91aeef333926461d3230/docs/evaluation/product-review.md#b7-1-e05) · [E06](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/c6ea5984cf9f3cf745ee91aeef333926461d3230/docs/evaluation/product-review.md#b7-1-e06) · [E07](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/c6ea5984cf9f3cf745ee91aeef333926461d3230/docs/evaluation/product-review.md#b7-1-e07) · [E08](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/c6ea5984cf9f3cf745ee91aeef333926461d3230/docs/evaluation/product-review.md#b7-1-e08) · [E09](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/c6ea5984cf9f3cf745ee91aeef333926461d3230/docs/evaluation/product-review.md#b7-1-e09) | S08 | 부하·병목·캐시·무효화; 미측정 명시 |
| 외부 서비스 의존성 | [E10](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/c6ea5984cf9f3cf745ee91aeef333926461d3230/docs/evaluation/product-review.md#b7-1-e10) · [E11](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/c6ea5984cf9f3cf745ee91aeef333926461d3230/docs/evaluation/product-review.md#b7-1-e11) · [E12](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/c6ea5984cf9f3cf745ee91aeef333926461d3230/docs/evaluation/product-review.md#b7-1-e12) · [E13](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/c6ea5984cf9f3cf745ee91aeef333926461d3230/docs/evaluation/product-review.md#b7-1-e13) · [E14](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/c6ea5984cf9f3cf745ee91aeef333926461d3230/docs/evaluation/product-review.md#b7-1-e14) | S07 | 429·타임아웃·재시도·대체 제공자 |
| 장애 대응 및 로깅 | [E15](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/c6ea5984cf9f3cf745ee91aeef333926461d3230/docs/evaluation/product-review.md#b7-1-e15) · [E16](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/c6ea5984cf9f3cf745ee91aeef333926461d3230/docs/evaluation/product-review.md#b7-1-e16) · [E17](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/c6ea5984cf9f3cf745ee91aeef333926461d3230/docs/evaluation/product-review.md#b7-1-e17) · [E18](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/c6ea5984cf9f3cf745ee91aeef333926461d3230/docs/evaluation/product-review.md#b7-1-e18) · [E19](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/c6ea5984cf9f3cf745ee91aeef333926461d3230/docs/evaluation/product-review.md#b7-1-e19) · [E20](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/c6ea5984cf9f3cf745ee91aeef333926461d3230/docs/evaluation/product-review.md#b7-1-e20) | S07 | 요청 ID·오류·복구·로그 |
| 인증 및 보안 | [E21](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/c6ea5984cf9f3cf745ee91aeef333926461d3230/docs/evaluation/product-review.md#b7-1-e21) · [E22](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/c6ea5984cf9f3cf745ee91aeef333926461d3230/docs/evaluation/product-review.md#b7-1-e22) · [E23](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/c6ea5984cf9f3cf745ee91aeef333926461d3230/docs/evaluation/product-review.md#b7-1-e23) · [E24](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/c6ea5984cf9f3cf745ee91aeef333926461d3230/docs/evaluation/product-review.md#b7-1-e24) | S04 | 4역할·세션·권한·쿠키·입력 검증 |
| 사용자 경험 및 예외 처리 | [E25](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/c6ea5984cf9f3cf745ee91aeef333926461d3230/docs/evaluation/product-review.md#b7-1-e25) · [E26](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/c6ea5984cf9f3cf745ee91aeef333926461d3230/docs/evaluation/product-review.md#b7-1-e26) · [E27](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/c6ea5984cf9f3cf745ee91aeef333926461d3230/docs/evaluation/product-review.md#b7-1-e27) · [E28](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/c6ea5984cf9f3cf745ee91aeef333926461d3230/docs/evaluation/product-review.md#b7-1-e28) · [E29](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/c6ea5984cf9f3cf745ee91aeef333926461d3230/docs/evaluation/product-review.md#b7-1-e29) · [E30](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/c6ea5984cf9f3cf745ee91aeef333926461d3230/docs/evaluation/product-review.md#b7-1-e30) · [E31](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/c6ea5984cf9f3cf745ee91aeef333926461d3230/docs/evaluation/product-review.md#b7-1-e31) | S05 | 진행 상태·오류·재시도·UI/UX |
| 비동기 처리 | [E32](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/c6ea5984cf9f3cf745ee91aeef333926461d3230/docs/evaluation/product-review.md#b7-1-e32) · [E33](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/c6ea5984cf9f3cf745ee91aeef333926461d3230/docs/evaluation/product-review.md#b7-1-e33) · [E34](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/c6ea5984cf9f3cf745ee91aeef333926461d3230/docs/evaluation/product-review.md#b7-1-e34) | S07 | await·비동기·이벤트 루프 |
| 웹 표준 및 접근성 | [E35](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/c6ea5984cf9f3cf745ee91aeef333926461d3230/docs/evaluation/product-review.md#b7-1-e35) · [E36](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/c6ea5984cf9f3cf745ee91aeef333926461d3230/docs/evaluation/product-review.md#b7-1-e36) · [E37](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/c6ea5984cf9f3cf745ee91aeef333926461d3230/docs/evaluation/product-review.md#b7-1-e37) · [E38](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/c6ea5984cf9f3cf745ee91aeef333926461d3230/docs/evaluation/product-review.md#b7-1-e38) | S05 | 키보드·접근성·웹 메타데이터·언어 |
| 코드 품질 및 유지보수성 | [E39](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/c6ea5984cf9f3cf745ee91aeef333926461d3230/docs/evaluation/product-review.md#b7-1-e39) · [E40](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/c6ea5984cf9f3cf745ee91aeef333926461d3230/docs/evaluation/product-review.md#b7-1-e40) · [E41](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/c6ea5984cf9f3cf745ee91aeef333926461d3230/docs/evaluation/product-review.md#b7-1-e41) · [E42](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/c6ea5984cf9f3cf745ee91aeef333926461d3230/docs/evaluation/product-review.md#b7-1-e42) | S08 | 현행 레포·목표 구조·모듈 책임·API |
| LLM | [E43](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/c6ea5984cf9f3cf745ee91aeef333926461d3230/docs/evaluation/product-review.md#b7-1-e43) · [E44](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/c6ea5984cf9f3cf745ee91aeef333926461d3230/docs/evaluation/product-review.md#b7-1-e44) | S06 | 답변 품질·모의/실제 평가·한도 |
| 인프라 | [E45](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/c6ea5984cf9f3cf745ee91aeef333926461d3230/docs/evaluation/product-review.md#b7-1-e45) · [E46](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/c6ea5984cf9f3cf745ee91aeef333926461d3230/docs/evaluation/product-review.md#b7-1-e46) · [E47](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/c6ea5984cf9f3cf745ee91aeef333926461d3230/docs/evaluation/product-review.md#b7-1-e47) | S03 | Docker/VM·전체 흐름·타임존 |

## 4. 사실·검증·발표의 동기화 규칙

- 각 슬라이드에는 슬라이드 ID, 한 가지 핵심 메시지, 관련 평가 ID, 학습 장/요구사항, 실제 소스 경로·커밋, 시험/근거 링크, 적용 환경·미검증 범위, 시간, 발표자 메모, 시연·대체 자료를 기록한다.
- 평가별 기존 답변은 30초 핵심(결론→이유→실제 근거)과 1~2분 심화(원리→구현→검증→한계·대안)로 준비한다. 질문이 해당되지 않거나 시험하지 못했다면 근거 및 다음 검증 절차를 설명한다.
- 실제 제품 코드는 현재 4개 사용자 역할과 18개 테이블 정의를 포함한다. 이는 읽기 전용 소스 조사 근거이며 4역할 모두의 지금 운영 동작 및 운영 DB의 행·테이블 수 실측 결과는 아니다. 12월 13일의 3역할·13개 테이블 전환 시험·과거 인증/AI 설명을 현행 사실로 재사용하지 않는다.
- 기존 19개 시험, 70개 시험 등은 각기 해당 커밋·시험 환경의 역사적 결과이다. 단순 합산하거나 최신 제품 전체 테스트가 새로 통과했다고 표시하지 않는다. 65개 방법론 적용 현황은 자체 조사 기준이며 공식 평가 점수가 아니다.
- 미구현 src 구조, DB 통합, PostgreSQL·캐시·큐, 부하 목표는 '개선 계획'으로 표시한다. 기존 디자인 시안은 실제 작동 화면과 구분하고 실제 캡처만 실행 근거로 사용한다.
- 소스·배포·DB·API·설계 변경이 발생하면 영향을 받는 평가 답변·추적표·슬라이드·대본·시연·포트폴리오에 갱신 필요(STALE)를 기록한다. 관련 증거만 갱신하고 원본은 보존한다. 모든 현재 상태를 문서 작성 시 자동 READY/PASS로 변경하지 않는다.

### 슬라이드 추적 정보의 예 (형식 예시, 새로운 검증 결과 아님)

| 항목 | 값 |
|---|---|
| 슬라이드 | S04 계정·승인·보안 |
| 평가 ID | B7-1-E21~E24 |
| 주요 코드 | [membership.py](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/c6ea5984cf9f3cf745ee91aeef333926461d3230/chatbot/membership.py) · [auth.py](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/c6ea5984cf9f3cf745ee91aeef333926461d3230/chatbot/auth.py) · [browser_sessions.py](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/c6ea5984cf9f3cf745ee91aeef333926461d3230/chatbot/browser_sessions.py) |
| 시험 소스 | [test_membership.py](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/c6ea5984cf9f3cf745ee91aeef333926461d3230/tests/test_membership.py) · [test_browser_sessions.py](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/c6ea5984cf9f3cf745ee91aeef333926461d3230/tests/test_browser_sessions.py) |
| 발표 메모 | 가입 승인과 실제 AI 권한은 독립. 사용자·매장·역할 범위 검증을 설명한다. |
| 현행 근거 상태 | 소스·시험 파일 존재 확인; 이번 문서 작성 중 신규 시험·실제 운영 재현 미실시 |
| 실제 결과 연결 | 해당 시험 실행 후 환경·커밋·결과·로그 링크 및 검증 한계를 추가한다. |

## 5. 최종 발표 준비 및 종료 관문

1. **공식 평가 확인:** 미션·평가 원문·기존 15장 교안 및 E01~E47 링크를 확인한다.
2. **버전 고정:** 발표할 제품 커밋, 실제 배포 버전과 모의/실제 AI 환경을 구분하며, 자료와 일치하는 승인된 환경을 선택한다.
3. **증거 검토:** 정상·실패·경계·격리·복구·성능 등의 실제 증거를 확인한다. 필요 검증만 수행하며 비용·운영·배포 승인 관문을 유지한다.
4. **슬라이드·대본 제작:** 증거 중심으로 구성한다. 정식 PPTX/PDF 작성 요청 시 파일 열기/렌더링, 글자 크기·잘림·겹침·도식 방향·출처·민감정보·최종 파일 일치 여부를 확인한다.
5. **시연 준비:** 승인된 클라우드의 격리 환경·합성 계정·임시 DB·모의 AI를 기본으로 삼는다. 운영 계정·비밀번호·API 키·실사용자 데이터는 노출하지 않는다. 실제 AI 또는 공개 사이트 시연은 별도 승인된 설정과 비용 범위에서만 진행한다. 이전 로컬/WSL 명령은 자동으로 실행하지 않는다.
6. **질의응답·학습자 리허설:** 사용자가 직접 30초 답변·심화 설명·재현을 한다. 평가자가 질문하면 EVAL ID로 코드와 증거를 찾는다. 자료 및 AI 시험의 준비 상태와 사용자 본인의 수행 상태는 별도로 기록한다.
7. **실패 대비·마무리:** 실시간 시연 실패 시 이전에 실제 확보한 캡처/로그와 버전을 표시한다. 포트폴리오에는 개인 기여 및 검증 한계를 명시한다. 인수 기준 충족 시 종료하고 무한 검증하지 않는다.

현재 상태: **본 안내·설계 기준 작성 완료.** 실제 정식 PPTX/PDF 제작, 슬라이드 렌더링, 최신 증거 갱신, 새 시험·독립 검증, 사용자 직접 리허설, 공식 발표·평가는 아직 수행하지 않았다.


## KP01~KP10 개선 후보 발표 갱신 (2026-12-16)

기존 발표 시간·15장 교안·47개 평가 ID는 유지한다. 신규 디자인 및 실제 개선 후보에는 다음 근거를 연결하되 운영 인수로 표시하지 않는다.

| 슬라이드 연결 | 개선 설명과 시연 근거 |
|---|---|
| S03 기술 구성 | [소스 폴더 안내](../../src/README.md), 기존 실행 명령·Docker 유지 |
| S04 역할·권한 | [코드 흐름](../knowledge/code-flow.md), 회원 신청의 명명된 필드, 승인 규칙 |
| S05 업무·저장 | [18개 테이블 ERD 및 데이터 사전](../knowledge/database.md), 예약·주문 상태 전이 |
| S06 AI 처리 | [상담 처리 흐름](../knowledge/code-flow.md), AI 시도와 성공 대화 차이, 저장 전 권한 재검증 |
| S07 오류·확장 | [개선 실행 기록](../engineering-improvement-execution.md), 단일 워커와 중복 제출 한계 |
| S09 시험 및 증거 | [실행 기록](../engineering-improvement-execution.md), 합성 데이터 검증·CI·독립 검증 상태 |

[기존 슬라이드](slides.md) · [발표 대본](script.md) · [시연](demo.md) · [포트폴리오](portfolio.md). 실제 발표자는 운영 결과와 후보 검증 결과를 분리해서 말한다. 신규 PPTX, 실사용 데이터 검증, 개인 리허설은 수행하지 않았다.
