# B7-1 실행 계획 V1.1

ChatGPT가 직접 설계·코드 작성·자체 검증·PR을 수행한다. Codex Cloud에는 실행검증·독립 검토·재현 및 원인 분석을 배정한다. 역할 11개와 엔지니어링 20개는 유지한다. 제품 배포 브랜치의 병합은 시험 및 기존 승인 조건 충족 이후에만 진행한다.

| 단계 | 책임 | 종료 조건 |
|---|---|---|
| B71-P00 | ChatGPT A01 | 운영 전환, 기존 코드·승인 디자인·계약 검토 |
| B71-P01 | ChatGPT A05/A07 | 매장 등록, 점주 배정, 서버 역할·자기 매장 격리 기반 및 시험 후보 PR |
| B71-V01 | Codex Cloud A09 | PR #11의 고정 커밋에서 독립 시험과 오류 분석 |
| B71-P02 | ChatGPT A02 | 고객 화면 구현·API 연결·PC/모바일 시험 (33/33 PASS, PR #13) |
| B71-V02 | Codex Cloud A09 | 고객 화면 독립 실행·승인 원본 비교 |
| B71-P03 | ChatGPT A03 | 점주 화면·자기 매장 조회/수정·권한 시험 (38/38 PASS, PR #15) |
| B71-V03 | Codex Cloud A09 | 점주 화면 독립 실행 및 승인 원본 비교 |
| B71-P04 | ChatGPT A04 | 시스템 관리자 화면·회원/매장/사용량 연동·KST 집계 (46/46 PASS, PR #17) |
| B71-V04 | Codex Cloud A09 | 관리자 화면 독립 실행 및 승인 원본 비교 |
| B71-P05 | ChatGPT A06/A05/A07 | 매장별 상담·메뉴·FAQ·내부 예약/주문·집계 (53/53 PASS, PR #19) |
| B71-V05 | Codex Cloud A09 | BLOCKED: 별도 자체 인수 감사 57/61, 의존성 5건, 독립 Cloud 미연결 |
| 후속 | ChatGPT A06/A08/A10 및 Codex Cloud A09 | AI·화면·업무 흐름 통합, 평가, 독립 시험, 승인된 Railway 배포 |

작업 원장은 [tasks.json](harness/tasks.json)에 기록한다. 직접 개발의 REVIEW는 코드 등록/자체 검증 상태이며 독립 검증 완료가 아니다. 증거와 인수인계 준비가 있는 작업은 독립 검증이 대기 중이어도 다음 직접 작업을 허용할 수 있다. 독립 검증과 운영 인수는 별도 관문으로 유지한다. P01은 27/27, P02는 33/33, P03는 38/38, P04는 46/46, P05는 53/53 자체 실행시험 PASS가 확인됐다. P05는 REVIEW 및 인수인계 준비 완료이다. V01~V04 독립 Codex Cloud 검증은 대기하고, V05는 BLOCKED이다. [추가 감사 결과](harness/records/B71-V05.md)의 QA-01~05 보완 및 승인 디자인 정밀화 후 새 후보에 대한 재검증을 수행해야 한다. 보완 전 제품 병합·배포 금지. 실제 AI 및 운영 배포 승인은 별도다. 독립적이고 승인된 작업은 별도로 진행 가능하다. 실제 에이전트가 없으면 생성했다고 보고하지 않는다.

## V05 수정 후보

[PR #23](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/pull/23) QA-01~05 수정 코드 등록, 의존성 취약점 0건 및 Docker·Node 시험 통과. 제품 시험 IN_PROGRESS; 기존 53개: success, 추가 11개: PENDING. 완료 결과는 해당 Actions 실행에서 확인한다. 독립 검증 및 배포 관문 유지.

## V05 최종 보완 결과

최종 수정 후보 d27dd4c3b42ca25d4e1794ce3858c1cb173c3dca: 기존 53/53 + 추가 11/11 = 64/64 PASS. QA-01~05의 코드/의존성 보완을 확인했다. pip-audit 알려진 취약점 0건, pip check 통과, Docker 격리·재시작 및 Node 하네스 37/37 PASS. 독립 Codex 검증, 디자인 세부 인수, 실제 AI 및 Railway 배포는 미완료. [실행 증거](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/actions/runs/49022153711). 다음 작업: 승인 디자인 세부 보완 및 독립 검증 준비.


## 최신 PR #26 인수 준비 (2026-12-13 KST)
고정 후보 8b94f577692b88945876efee892c9e6db51825b3: 제품 67/67, 기존 Node 하네스 37/37, CI 4/4, Python 알려진 취약점 0건, Docker PASS. 실제 PC·모바일 6개 화면과 승인 원본 3종 육안 대조, 구조 반영 확인/최종 디자인 인수 대기. 독립 Codex Cloud 미연결, 실제 AI 미실행, Railway 기존 배포 SLEEPING·등록 백업 0건. 기존 47개 추적 상태 유지. [최신 인수 준비 기록](harness/records/B71-release-readiness.md). 제품 병합·운영 변경·실제 AI 호출은 기존 승인 관문을 통과하기 전 금지.

## MCP 직접 실행 및 평가 근거 보강 (2026-12-13 KST)

[상세 기록](harness/records/B71-MCP-EVALUATION-20261213.md). 이전 후보 Ubuntu 79/79 PASS, 최신 제품 `bcbb6f3ea38fedbaae96af018c4de5b4ff347f9f`의 CI 4/4 success 및 보완 모바일 2/2 PASS, 별도 평가 시험 4/4 PASS. E05/E06/E09/E19/E24의 제한된 로컬 근거 추가. 공식 47개 상태(29 로컬·모의 PASS / 18 NOT_VERIFIED), 독립 검토·실제 AI·운영 백업/배포·최종 디자인 승인 관문은 유지. 다음은 접근성·평가 자료 보강과 사용자 승인 조건 확인이다. 제품 브랜치 병합 또는 배포 없음.

## 접근성 및 발표 자료 보강 (2026-12-13 KST)

[실행 증거](harness/records/B71-ACCESSIBILITY-PRESENTATION-20261213.md) · [최신 발표·시연 원고](docs/presentation/B71-MCP-DEMO-20261213.md). 전용 Playwright 고정 회귀 79/79 PASS. 일반 Python의 소켓 제한으로 신규 접근성 시험은 미실행; 초안 PR #26에 시험 3개를 추가하고 CI 49048542429에서 검증 중이다. 새 시험의 결과를 확인하기 전에는 접근성 완료로 표시하지 않는다. 공식 평가 상태, 교안, 제품 병합·실제 AI·배포 승인 관문은 유지한다.

## 접근성 재시험 완료 및 외부 실행 준비 (2026-12-13 KST)

[상세 증거](harness/records/B71-ACCESSIBILITY-PRESENTATION-20261213.md). 시험 파일만 보완한 후보 `0b6eb1386966d4b38b6bf002c22b10dee7314a81`의 CI 49048885882는 4/4 success, 제품·접근성 시험 70/70 PASS. 실제 AI 호출 전 오프라인 2회 답변·저장·제3회 차단 시험 PASS, 실제 외부 AI 호출 0회. Railway 읽기 전용 확인: 기존 staging SLEEPING, 등록 백업 0건. 다음 관문은 실제 AI 시험 범위·비용·비밀 주입·허용 외부 연결 승인과 운영 볼륨 백업 승인, 독립 검토 및 최종 디자인 인수이다. 공식 47개 평가 상태와 배포 브랜치 병합 금지 조건 유지.

## 기존 배포 복구 및 DB 백업 완료 보고 (2026-12-13 KST)

사용자 승인에 따라 기존 `ee944ca71a5f29be5340b05b28f61bcf3eace336` 배포 이미지만 재사용, Railway SUCCESS 및 기존 데이터 볼륨 연결 유지 확인. 사용자 WSL2 실제 실행 결과 SQLite 논리 백업 61440 bytes, 무결성·해시 검사 PASS. 백업 생성 완료(사용자 실행 보고), 직접 파일 재검사·독립 복사본 복원 시험은 미실시. 최신 후보 배포 또는 PR 병합 없음. 다음은 비공개 로컬 복원 시험과 승인된 실제 AI 계정 모델 접근·비용 한도 확인이다. 기존 평가 상태 및 독립 인수 관문 유지. [상세 기록](harness/records/B71-ACCESSIBILITY-PRESENTATION-20261213.md).

## 실제 AI 연동 시험 통과 (2026-12-13 KST)

사용자 승인 범위 내 실제 `gpt-6-luna` 생성 2/2 성공, 기초 문맥 표식과 임시 DB 저장 2건 확인, 제3회 제공자 호출 차단. 총 입력 111 / 출력 24 / 135 tokens, 표준 단가 예상 USD 0.0000231, 실제 청구 대조 미확인. 승인된 생성 횟수 소진으로 재호출 금지. 시험은 사용자 로컬 격리 환경에서 수행했으며 운영 AI 품질 전체 및 독립 인수와 구분한다. 다음은 비공개 SQLite 복원 시험·청구 확인·독립 검토·최종 디자인 인수이다. 최신 제품 배포/PR 병합 승인 관문 및 공식 평가 상태 유지. [상세 기록](harness/records/B71-ACCESSIBILITY-PRESENTATION-20261213.md).

## 기존 DB 백업 및 별도 복원 시험 완료 (2026-12-13 KST)

사용자 WSL2 실제 백업 복원 결과 7/7 PASS, 사용자 테이블 9개. 원본 SHA-256·무결성·외래키·논리 내용 일치·원본 보존·임시 파일 정리 확인. MCP 자체 시험 PASS와 사용자 실행 보고를 구분한다. SQLite 논리 백업 및 로컬 복사본 복원 시험 완료 고정. 운영 DB 복원 및 전체 재해 복구는 수행하지 않았다. 다음은 API 청구 원장 대조, 독립 검토·최종 디자인 인수 및 별도 승인된 최신 배포이다. 공식 평가 상태와 PR 병합/최신 배포 승인 관문 유지. [상세 기록](harness/records/B71-ACCESSIBILITY-PRESENTATION-20261213.md).

## 실제 백업 복사본의 최신 DB 구조 전환 완료 (2026-12-13 KST)

사용자 WSL2 실제 백업 복사본 검사 UPGRADE_COPY=PASS, 기존 9개 + 신규 4개 = 13개 테이블. 후보 DB 모듈 해시 일치, 기존 행/구조 보존, 반복 초기화·무결성·외래키·원본 보존·임시 복사본 정리 PASS. MCP 자체 시험과 사용자 실제 파일 실행 보고를 구분한다. 백업·복원·스키마 전환 검증 완료 고정. 운영 DB 변경 및 최신 제품 병합·배포 없음. 다음: Docker 베이스 digest 검토, 배포 환경 AI 비용 제한 확인, 독립 검토·최종 디자인 인수, 실제 청구 대조와 별도 배포 승인. [배포 준비 기록](harness/records/B71-release-readiness.md). 공식 평가 상태 유지.

## Docker 기본 이미지 고정 및 배포 설정 확인 (2026-12-13 KST)

기존 성공 CI에서 확인한 Python 3.12-slim digest를 Dockerfile에 고정. 후보 `9a85f930b42c21c1b1f68a7346a4bbdf3338aea5`, Dockerfile만 변경, 초안 PR #26 유지. CI 49059260909 조회 시 container/harness/dependencies 3/4 success, regression in_progress. 실제 고정 이미지 빌드·비루트·HTTP·인증·모의 AI·재시작 데이터 보존 PASS. Railway 연결 브랜치·기존 배포/볼륨 유지. 환경변수 값은 OAuth 권한상 숨김, AI 모드 및 비용 설정값 미확인. 최신 후보 회귀 완료, mock 모드 확인, 독립 검토와 최종 디자인 수락 및 별도 배포 승인 관문 유지. [상세 기록](harness/records/B71-release-readiness.md).

## 고정 이미지 최종 CI 확인 및 기존 AI 모드 확인 (2026-12-13 KST)

후보 9a85f930b42c21c1b1f68a7346a4bbdf3338aea5 CI 49059260909 최종 4/4 success, 실제 회귀 로그 70/70 PASS. Docker 기본 이미지 고정 및 자체 검증 완료. 사용자가 Railway AI_MODE=live 확인을 보고했다. 추가 유료 생성 금지, 기존 운영 설정 유지, 최초 후보 배포 검증은 mock 모드 권고. 독립 검토·최종 디자인 인수 및 별도 환경 변경/배포 승인 관문 유지. [상세 기록](harness/records/B71-release-readiness.md).

## 사용자 mock 설정 전환 및 기존 서비스 정상 확인 (2026-12-13 KST)

사용자가 AI_MODE=mock 변경 보고. Railway 새 배포 3d7f014c-fb81-446c-ab44-dab467c43258 SUCCESS, 1/1 실행, 기존 볼륨 유지. 기존 제품 대비 문서만 변경된 1ff9be1 배포, 최신 후보 9a85f93 미배포. OAuth 값 숨김으로 실제 모드 독립 확인 불가. 독립 검토·디자인 수락·별도 배포 승인 유지. [상세 기록](harness/records/B71-release-readiness.md).

## 사용자 최종 디자인 인수 승인 (2026-12-13 KST)

사용자가 PR #26 고정 후보 `9a85f930b42c21c1b1f68a7346a4bbdf3338aea5`의 고객·점주·시스템 관리자 화면 디자인 3/3을 최종 승인했다. 실제 PC·모바일 화면과 원본 간 차이를 검토한 현 후보 디자인 인수를 완료로 고정한다. 독립 검증 V01~V05 및 실제 API 청구 대조는 미완료이며 제품 병합·배포는 각각 별도 승인 대상이다. PR 초안·미병합 유지, 최신 제품 미배포, 공식 평가 상태 변경 없음. [승인 근거 및 배포 준비 기록](harness/records/B71-release-readiness.md).

## 평가 답변·근거 및 발표 원고 최신화 (2026-12-13 KST)

최신 후보 9a85f93 기준 평가 답변·근거·현장 안내 각 47개 및 발표 원고를 갱신하고 GitHub readback 확인. 공식 평가 원문, 후보 추적 상태 29/47 로컬·모의 PASS / 18 NOT_VERIFIED 및 사용자 구술 판정은 변경하지 않았다. [평가 안내](docs/evaluation/EVALUATION_GUIDE.md) · [발표 원고](docs/presentation/B71-MCP-DEMO-20261213.md). 독립 검증 경로 미확보, WSL 실행기 목록 FRESH_TEAM_PROJECT_NOT_CONFIGURED. 최신 독립 검토는 PROMPTS.md 지시문대로 별도 환경에서 수행해야 한다. 사용자 요청에 따라 승인된 범위 내 연속 진행하며 별도 권한·결정이 필요한 경우에만 요청. 제품 병합·배포 승인 및 독립 검증 관문 유지.

## 독립 검증 Cloud 요청 경로 및 환경 차단 확인 (2026-12-13 KST)

PR #26의 고정 후보 9a85f93에 GitHub @codex 독립 읽기 전용 검증 요청 1회 등록([요청](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/pull/26#issuecomment-7665130719)). [실제 Codex 봇 응답](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/pull/26#issuecomment-7665132630)은 저장소용 Cloud 환경 생성을 요구했다. Cloud 작업 시작·결과 없음, V01~V05 독립 검증 미완료. 사용자가 환경을 생성한 뒤 같은 고정 후보의 요청과 결과를 확인한다. 기존 자체 검증 및 디자인 승인은 완료 고정. 기존 제품 PR 병합 기록은 확인했으나 실제 팀원별 10개 유의미한 커밋은 미검증. 최신 제품 병합·배포는 별도 승인, 신규 API 호출 금지. [상세 기록](harness/records/B71-release-readiness.md).

## Cloud 환경 생성 후 독립 검증 재요청 결과 (2026-12-13 KST)

사용자 환경 생성 완료 보고 후 PR #26 독립 검증 재요청 7665949467, Codex 봇 7665951049가 환경 필요 오류를 다시 반환. 최신 공식 안내상 기존 GitHub 연동은 Legacy Cloud를 이용한다. 새로 게시한 환경에서 직접 작업을 시작하는 방법을 권고하되 실제 환경 유형/연결은 미확인. 독립 검증 BLOCKED, 동일 댓글 재요청 반복 금지, 기존 승인 및 배포 관문 유지. [상세 기록](harness/records/B71-release-readiness.md).

## 별도 Codex Cloud 독립 실행 PASS 보고 수신 (2026-12-13 KST)

사용자 전달 독립 검증 기록 B71-A09-20261213T0433Z-9a85f930, 후보 9a85f93, V01~V05 5/5 PASS 보고, 제품 70/70·Node 37/37·컨테이너·의존성 감사 및 화면 비교 통과 보고. 원본 REPORT.md와 로그 묶음은 Cloud 작업공간에만 있어 현재 직접 열람하지 못했으므로 인수 검토 PENDING_EVIDENCE. 검증 재실행 불필요. PR #26 및 선행 6개 제품 PR의 연결 관계 확인; 후보는 기존 배포 소스보다 17커밋 앞서며 38파일 차이. 독립 결과의 원본 증거 확보 후 병합·배포 각각 별도 승인. 실제 API 청구 대조 및 운영 검증, 공식 평가/협업 증거 조건 유지. [상세 기록](harness/records/B71-release-readiness.md).

## 최종 출시 전환 준비 (2026-12-13 KST)

독립 검증 PASS 보고는 보존하되 원본 인수 PENDING_EVIDENCE. 배포 연결 브랜치 및 기존 데이터 볼륨, 최신 후보의 Docker 실행 설정을 읽기 전용으로 확인했다. 기존 Railway 배포는 1ff9be1, SLEEPING, 최신 후보는 9a85f93, 미병합·미배포. 자동 배포 차단 확인과 제품 트리 일치 검증을 포함한 안전한 출시 순서를 [배포 준비 기록](harness/records/B71-release-readiness.md)에 반영했다. 원본 인수 뒤 병합 및 배포를 각각 별도 승인받으며, 기존 데이터 및 AI 비용 제한을 보호한다. 새로운 시험 반복이나 제품·운영 변경 없음.

## 독립 검증 원본 인수 완료 (2026-12-13 KST)

증거 커밋 15d9c3f68b5654195d644046955eaddfaa12c484의 원본 보고서와 압축 묶음을 직접 읽고 검증했다. gzip CRC·보고서 동일성, SHA256SUMS 등재 56/56, 제품 로그 70/70, Node 37/37, 의존성 18개 알려진 취약점 0건, 컨테이너 재시작/반복 초기화 보존 PASS. 최종 통합 후보 9a85f930b42c21c1b1f68a7346a4bbdf3338aea5 기준 V01~V05의 mock·임시 DB 검증 원본 인수 완료. Cloud 플랫폼 task ID 미노출, 독립 컨테이너의 Cloud 환경별 임시 빌드 조정은 제한으로 유지하며 하네스 기계 원장의 완료 조건은 임의로 완화하지 않는다. [상세 검토](harness/records/B71-release-readiness.md) · [원본 보고서](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/15d9c3f68b5654195d644046955eaddfaa12c484/docs/evidence/b71-independent-9a85f930/REPORT.md). 이후 플랫폼 ID 미노출 수락 및 별도 병합 승인, 자동 배포 차단 확인, 별도 최신 배포 승인, 운영 시험과 최종 평가 순서 유지. 제품 변경·병합·배포 없음.
