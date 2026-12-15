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

## 실제 AI 및 백업 승인 후 실행 결과 (2026-12-13 KST)

- 사용자 승인 범위: 실제 AI 생성 시도 최대 2회, 총 API 비용 USD 1 이내. 모델 접근 및 비용 제한 수단 사전 확인. 기존 Railway 데이터 백업 생성 승인. 운영 배포는 별도 승인.
- OpenAI 공식 모델/요금/한도 문서 확인: gpt-6-luna, Chat Completions 지원, 표준 짧은 문맥 입력 USD 0.10/100만 토큰·출력 USD 0.50/100만 토큰. 프로젝트 강제 비용 한도는 집계 지연에 따른 초과 가능성이 있어 전용 프로젝트, 여유 비용 및 요청 제한을 함께 적용한다. 공개 모델 지원과 사용자 계정별 이용 가능 여부는 구분한다.
  - https://developers.openai.com/api/docs/models/gpt-6-luna
  - https://developers.openai.com/api/docs/pricing
  - https://developers.openai.com/api/docs/guides/spend-limits
- 현재 MCP 네트워크 DISABLED, FastAPI mock 전용. 외부 생성 호출 0회, 계정 모델 접근 미확인, 실제 AI 비용 0. 계정 비밀값 조회·전송, 신규 운영 설정 변경 없음.
- Railway 기존 staging b7-1-chatbot의 /app/data 볼륨을 대상으로 수동 백업 1회 요청. Railway가 Pro 미가입으로 명시 거부했으며 아무 백업도 생성되지 않았다. 읽기 전용 재확인: 백업 0건, 일정 없음, 기존 배포 ee944ca71a5f29be5340b05b28f61bcf3eace336 SLEEPING 유지. 플랜 변경이나 재배포 없음.
- WSL 시험 복사본에 사용자 직접 실행용 준비 파일 2개를 추가하고 MCP 오프라인 자체 시험을 실행했다. 제품 소스와 공식 평가 원문은 수정하지 않았다.
  - scripts/b71_approved_trial.py, SHA-256 cf34b25a06583dfeb54832de08546e5988009fd0a54459b3bee379cce0f68701: 원본 시험 해시·2회 생성 시도·256 출력 토큰·재호출 금지 조건 확인. 모델 GET 조회, 사용자 전용 프로젝트 강제 한도 확인 절차와 승인 재실행 방지 기록. 자체 시험 PASS (uc1_3d5a8b9c2e4f41a0b73169d8c5f20e67), 외부 요청 0. 문서 기준 보수적 표준 텍스트 비용 추정 USD 0.525384는 실제 청구액이나 제공자 강제 한도 검증이 아니다.
  - scripts/b71_railway_sqlite_export.py, SHA-256 c6481f736f6ad26a9019a7f1bac619353fce05419634c95cee67d3afba92fe10: 기존 허용 Railway CLI SSH로 지정 데이터 볼륨의 SQLite DB를 읽기 전용 백업하고 로컬 비공개 폴더에 전송·SHA-256·무결성 검증하는 대체 절차. 합성 데이터 정상/잘림 검증 자체 시험 PASS (uc1_1c8a4725e3bd46a9b2f5d07c64319e80), Railway SSH 호출 0. 실제 서비스 SSH 접속·DB 백업·복원은 미검증이며 절전 서비스 기동에 따른 리소스 사용 가능성이 있다. DB 단독 백업이지 전체 볼륨 스냅샷이 아니다.
- 다음 작업: 사용자 로컬 Ubuntu의 승인된 네트워크 및 API 프로젝트 한도를 확인하고 1회 한정 시험 실행. Railway CLI/SSH 인증 후 DB 논리 백업 수행, 민감한 DB 파일은 채팅·GitHub에 업로드하지 않는다. 결과 메타데이터만 공유하여 검증. 운영 배포 및 독립 인수 관문 유지.

## 기존 Railway 배포 복구 및 SQLite 논리 백업 완료 보고 (2026-12-13 KST)

- 사용자 승인에 따라 기존 staging 배포의 제자리 재시작을 시도했으나 Railway가 Deployment is not restartable로 거절했다. 별도 승인 후 기존 배포 ID 1f3e0873-5602-4b51-9717-af900929b002의 빌드만 재사용했다.
- 새 배포 ID 0742aa00-1fed-4082-87ba-aafc116aba8f, 커밋 ee944ca71a5f29be5340b05b28f61bcf3eace336 일치, 2026-12-13 11:27:26 KST SUCCESS, 복제본 1/1 실행, 오류 0. 기존 볼륨 ID dd8343dc-145a-4871-bfbf-4361908b0ea0 및 /app/data 연결 유지, 설정 변경 없음. 최신 후보 0b6eb13 미배포.
- 사용자 로컬 WSL2 Ubuntu 터미널의 실제 SQLite 내보내기 결과(11:30:02 KST): BACKUP=PASS; LOCAL_INTEGRITY_CHECK=PASS, 61440 bytes(60 KiB). SHA-256 일치 검사가 포함된 내보내기 스크립트가 정상 종료했다. 사용자 로컬 파일의 직접 재조회는 수행하지 않았으며 DB 원문·계정 정보·키·로컬 저장 경로는 이 공개 기록에 포함하지 않는다.
- SQLite 논리 백업 생성은 사용자 실행 결과에 근거해 완료로 고정한다. Railway 관리형 볼륨 스냅샷은 생성되지 않았다. 백업 전후 원본 행 대조, 독립 복사본 복원 시험 및 실제 운영 복원은 미실시. 원본 DB를 교체하지 않는다.
- 다음 관문: 사용자 로컬 비공개 복사본의 복원 시험 및 이미 승인된 실제 AI 최대 2회/총 USD 1 시험의 계정 모델·비용 제한 사전 확인. 최신 제품 배포 및 독립 인수는 별도 관문 유지. Codex 호출 없음.

## 실제 AI 모델 접근 사전 검사 통과 (2026-12-13 KST)

- 사용자 WSL2에서 `python -m scripts.b71_approved_trial` 실행 보고: PROBE_SHA256=PASS, MODEL_HTTP_STATUS=200, MODEL_ACCESS=PASS, READ_ONLY_PREFLIGHT=PASS. 생성 호출 0회. API 키·프로젝트 비밀값은 기록하지 않는다.
- 모델 메타데이터 조회에 성공했으며 실제 답변 생성 권한·결과·문맥 및 비용은 아직 검증하지 않았다. 승인 한도는 생성 시도 최대 2회, 출력 256토큰/회, 총 USD 1 이하, 자동 재시도 금지로 유지한다. USD 0.525384는 보수적 비용 추정치이지 청구액 또는 서비스 제공자의 강제 지출 상한이 아니다.
- 공식 지출 제한 문서 재확인: https://developers.openai.com/api/docs/guides/spend-limits . 시험 전용 프로젝트의 남은 예산과 강제 한도 활성화, 다른 트래픽 없음 확인 후 사용자 로컬에서 `--execute`로 1회 한정 실행. 집계 지연 가능성이 있어 요청 자체의 제한도 유지한다. 실패/불확실 시 재실행하지 않고 이용량 확인.
- 최신 제품 배포, 운영 설정 변경, 독립 인수 및 별도 복원 시험 상태는 변경하지 않았다.

## 실제 AI 연동 시험 통과 (2026-12-13 KST)

- 사용자 승인 B71-20261213-MAX2-USD1의 WSL2 실제 실행 보고: 2026-12-13 11:42 KST, TRIAL=PASS, GENERATION_ATTEMPTS=2, MODEL_HTTP_STATUS=200, PROBE_SHA256=PASS, mode=live. 사용자 CONFIRM 입력으로 사전 조건 확인을 보고했다. 계정 한도 화면이나 실제 청구 원장은 직접 조회하지 않았다.
- 모델 gpt-6-luna, 승인된 Chat Completions API, 격리 임시 SQLite, 합성 시험 계정과 질문. 첫 번째와 후속 질문에서 예상 문맥 표식 포함 여부 검사 통과, 저장 기록 2개, 세 번째 제공자 요청은 전송 전에 차단되고 저장되지 않음(HTTP 502 / AI_UNAVAILABLE은 의도된 차단 시험). 자동 재시도 없음. 승인 범위의 실제 생성 시도 2회 소진. 동일 승인 재실행 금지.
- 제공자 응답 사용량: 첫 호출 입력 38 / 출력 12 / 합계 50, 두 번째 입력 73 / 출력 12 / 합계 85. 총 입력 111 / 출력 24 / 135 tokens. 공식 짧은 문맥 표준 단가(입력 USD 0.10, 출력 USD 0.50 / 100만 토큰) 기준 계산 USD 0.0000231. 출처 https://developers.openai.com/api/docs/models/gpt-6-luna?site_locale=en . 실제 청구액 및 프로젝트 사용량 원장 대조는 별도 확인 필요.
- T05 실제 AI 연결·기초 문맥·저장·호출 제한 시험은 사용자 실행 로그 기준 PASS. 단, 표식 포함 여부의 제한적 검증이며 답변 전문의 정확한 일치, 매장 상담 품질 전체, 실제 공개 서비스에서의 AI 연동 또는 독립 검증을 의미하지 않는다.
- API 키, 계정 정보, DB 원문, 요청 ID는 공개 문서에 포함하지 않는다. 임시 시험 결과이며 실제 운영 데이터에는 쓰지 않았다.
- 다음 관문: 실제 사용량 청구 대조, 기존 SQLite 백업의 별도 복사본 복원 시험, 독립 검토 및 디자인 인수. 최신 제품 배포·PR 병합은 별도 승인. 공식 47개 평가 상태 유지.

## 기존 SQLite 백업의 별도 복사본 복원 검증 완료 (2026-12-13 KST)

- 격리 Ubuntu 미션 폴더에 scripts/b71_restore_check.py를 추가했다. SHA-256 220bf797fd8a1b3f93f0d63e3d0cfbb650bcf89309033bb84ee882253d9d475b. MCP 직접 자체 시험 uc1_98bc3c3648ac4a95bb5332c1e9a7456e: 종료 코드 0, 정상 복원·잘못된 해시 거부·손상 DB 거부 PASS.
- 사용자 WSL2에서 앞서 생성된 실제 백업(61440 bytes)의 별도 임시 SQLite 복원 시험을 실행한 결과를 보고했다: RESTORE=PASS; SOURCE_SHA256=PASS; INTEGRITY_CHECK=PASS; FOREIGN_KEYS=PASS; LOGICAL_CONTENT_MATCH=PASS; SOURCE_UNCHANGED=PASS; TEMP_COPY_REMOVED=PASS; USER_TABLES=9.
- 복원 전후 논리 덤프 해시와 사용자 테이블 수 일치, 원본 파일 크기·해시 유지, 외래키 및 무결성 검사 통과. 실제 DB 원문은 공개하지 않는다. 원본 운영 DB를 교체하거나 기존 백업을 삭제하지 않았다.
- SQLite 논리 백업 생성 및 로컬 복사본 복원 시험 완료로 고정한다. 실제 파일 시험은 사용자 실행 보고 기반이며 MCP가 사용자 홈의 DB를 직접 열어 본 것은 아니다. 운영 환경 전체 재해 복구 시험, Railway 관리형 볼륨 스냅샷 및 백업 시점 이후의 변경 데이터까지 검증한 것은 아니다.
- 다음 관문: 실제 API 청구 원장 대조, 독립 검토 및 최종 디자인 인수, 승인된 배포 준비. 최신 제품 배포·PR 병합 미실시. 기존 공식 평가 상태 유지. Codex 호출 없음.
