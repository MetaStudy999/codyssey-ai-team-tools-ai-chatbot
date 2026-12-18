# B7-1 매장·역할 기반 첫 구현 (ChatGPT 직접 개발)

기준 제품 브랜치: `mission/b7-1-dev-20261212-01`, 기준 커밋 `1ff9be11dd838aa0f478f6f99396f953290065bb`.
기존 인증, AI 호출 한도, 사용자별 대화와 관리자 최초 등록을 유지한다.

## API 계약

| API | 권한 | 동작 |
|---|---|---|
| GET /api/me | 로그인 | 기존 필드 유지, role(customer/store_owner/system_admin) 및 store_id 추가 |
| GET /api/admin/stores | 시스템 관리자 | 매장/점주 목록(100개 페이지) |
| POST /api/admin/stores | 시스템 관리자 | 기존 계정에 매장 1개 배정 |
| GET /api/owner/store | 점주 | 자기 매장만 조회 |
| PUT /api/owner/store | 점주 | 자기 매장의 공개 이름·설명 수정 |
| GET /api/stores | 로그인 | 공개 매장 이름·설명(점주 계정 ID 제외) |

서버가 인증된 세션의 user_id로 소유 매장을 찾는다. 입력으로 다른 매장 ID/점주 ID를 받지 않는다. 한 계정당 한 매장만 지원하는 초기 범위이며 관리자 자신에게는 점주 권한을 추가하지 않는다. 관리 모드 비활성 상태에서 관리자·점주 API를 차단한다. 기존 DB에 stores 테이블을 추가하는 방식이며 운영 데이터 삭제·변환을 수행하지 않는다.

## 검증 및 인수

```bash
python -m unittest discover -s tests -p test_store_access.py -v
```

새 시험은 권한·교차 매장 격리·입력 검증·저장 유지·비활성 모드를 다룬다. 실제 실행 결과는 PR/시험 기록에서 확인한다. 새 GitHub Actions 검증은 격리 Docker에서 실제 외부 AI 호출 없이 실행하도록 구성한다. 독립 Codex Cloud 검증과 실제 운영 DB 마이그레이션은 미확인이다. 매장별 대화/메뉴/예약/주문/통계 및 3종 화면은 후속 단계이며 아직 구현 완료가 아니다. 기존 배포 브랜치·Railway 볼륨을 변경하지 않는다.
