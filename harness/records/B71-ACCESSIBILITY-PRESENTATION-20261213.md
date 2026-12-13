# B7-1 접근성 및 발표 자료 보강 (2026-12-13 KST)

## 기준 및 변경 범위
- 기존 제품 기준: [bcbb6f3](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/commit/bcbb6f3ea38fedbaae96af018c4de5b4ff347f9f).
- [PR #26](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/pull/26)에 접근성 시험 파일만 추가했다. [시험 커밋 523c1ad](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/commit/523c1add5729d18d9c9c90da3641f63086ee7f96). PR은 초안 상태이며 제품 병합·운영 배포를 하지 않았다.
- 신규 시험: [tests/test_release_audit_accessibility.py](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/523c1add5729d18d9c9c90da3641f63086ee7f96/tests/test_release_audit_accessibility.py). 고객·점주·관리자별 Tab/Enter 이동, 레이블, 키보드 초점, 모바일 메뉴 상태 및 320/375/390/1440px 화면 가로 넘침을 확인하도록 작성했다. Ubuntu 원본 SHA-256: `675002eae14ed6a2452289e0db1623ded5dbf92002eba5fe09481de4987ec2d0`.

## 실행 증거
| 실행 | 결과 | 한계 |
|---|---|---|
| 일반 Python 접근성 시험 uc1_8c6a3f425d1049f2ab7c1e68d0539b24 | BLOCKED: socket 생성 PermissionError, 0개 실행 | 격리 정책에 의한 환경 제한. 제품 접근성 실패로 기록하지 않음 |
| 전용 Playwright 회귀 uc1_8b7ea4c2d61349b0ad3f25e6c19a407f | 79/79 PASS, 76.627초, 실패·오류·건너뜀 0 | 기존 고정 회귀 목록이며 새 접근성 시험 3개가 실행됐다는 증거 없음 |
| [새 GitHub CI 49048542429](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/actions/runs/49048542429) | IN_PROGRESS (조회 시점) | 신규 시험 결과 확정 전에는 E35/E36 전체 접근성 통과를 주장하지 않음 |

로그인/가입 레이블 중복에 따른 시험 자체의 선택자 모호성을 사전 수정하여 PR에 등록했다. 기존 보안 정책을 변경하지 않았고 Codex 호출은 없었다.

## 발표 및 시연 자료
[최신 발표·시연 원고](../../docs/presentation/B71-MCP-DEMO-20261213.md)를 main 문서에 추가했다. 10장 구성, 7분 발표 대본, 고객·점주·관리자 시연, 아키텍처 및 평가 예상 답변을 포함한다. 과거 원고와 확정 교안 15장, 평가 원문 47개는 보존했다. 실제 AI·운영 부하·최종 디자인 수락·독립 검토·운영 배포 등은 미완료로 구분한다. 실제 발표 파일(PPTX)과 사용자 구술 수행은 이번 작업 범위에 포함되지 않는다.

## 다음 관문
신규 접근성 시험의 실제 결과를 조회하고 실패 원인이 제품인지 시험 자체인지 구분하여 보완한다. 공식 평가 상태(29 로컬/모의 PASS, 18 NOT_VERIFIED)와 기존 승인 관문을 유지한다. 실제 AI와 운영 배포는 별도 승인 없이 실행하지 않는다.

## 접근성 재시험 확정 및 외부 실행 사전 점검 (2026-12-13 KST)

- 최초 CI 49048542429: 기존 67개 제품 시험과 고객 접근성 시험 통과, 점주·관리자 시험 2개 실패. 실제 로그에서 숨겨진 다른 역할 양식과 같은 '매장 이름' 레이블을 동시에 선택한 strict-mode 오류를 확인했다.
- 수정 후보 [0b6eb13](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/commit/0b6eb1386966d4b38b6bf002c22b10dee7314a81): 시험 파일에만 역할별 양식 범위를 지정했다. 시험 기준을 완화하거나 제품 기능·CSS·승인 디자인을 변경하지 않았다. 수정 시험 파일 SHA-256 `e7579f576bac2ad807dcb8a1405a3f19394589702d1ff041115144db94b36390`.
- [CI 49048885882](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/actions/runs/49048885882): 4/4 작업 success. 기존 53개와 추가 17개(기존 인수 14 + 신규 접근성 3) 모두 통과, 총 70/70. 회귀 작업 실제 로그에서 고객·점주·관리자 키보드 시험의 PASS를 각각 확인했다. 각 역할의 320/375/390/1440px 가로 넘침, Tab/Enter 경로, 입력 레이블·초점 표시 검사 포함. 화면 읽기 프로그램, 모든 업무 경로, 전체 WCAG 적합성 및 학습자 직접 구술은 별도이다.
- 실제 AI 호출 전 오프라인 검사: 후보의 `scripts/b71_live_probe.py` 원본을 격리 Ubuntu 시험 복사본에 전송하고 `python3 -m scripts.b71_live_probe`를 직접 실행했다. SHA-256 `b7ad9f001eb924d9e5267ec72ac5a35ee124cc2c9b3308b8fe4f1429b04faebe`, 실행 uc1_d624be071a5e469f8c320df7b59a1e84. 모의 답변 2건, 문맥 유지, 저장 2건, 제3회 제공자 전송 전 차단, 종료 코드 0. 보고된 토큰은 합성 값이며 실제 제공자 사용량이나 비용이 아니다. 실제 외부 호출 0회.
- Railway 읽기 전용 사전 점검: 기존 staging 서비스 b7-1-chatbot, 마지막 배포 ee944ca71a5f29be5340b05b28f61bcf3eace336 SLEEPING, 연결 브랜치 mission/b7-1-dev-20261212-01, 롤백 가능 표시. 보류 설정 변경 없음. 볼륨 등록 백업 0건·백업 일정 0건. 환경 변수 이름만 확인했고 비밀값·실제 모델 설정값은 조회하지 않았다. 기존 배포를 깨우거나 변경하지 않았다.
- 다음 관문: 실제 모델 식별자·계정 접근·단가·강제 비용 상한·비밀 주입·승인된 외부 연결 경로를 확인한 후 최대 2회 실제 시험을 사용자 승인 범위에서 수행한다. 배포 전 기존 볼륨 백업과 별도 복원 시험도 승인 범위에서 수행한다. PR 병합·운영 배포·독립 검토 및 최종 디자인 인수는 기존 관문을 유지한다. 공식 평가 상태 29/47 로컬·모의 PASS / 18 NOT_VERIFIED 유지. Codex 호출 없음.
