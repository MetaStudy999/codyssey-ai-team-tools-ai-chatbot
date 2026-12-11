# B7-1 모의 평가 계획

정답을 먼저 제시하지 않는다. 사용자 직접 답변·시연 및 추가 질문, 실제 독립 평가 역할 유무를 기록한다. 10~30초 핵심, 1~3분 상세, 30초 재현 시작은 훈련 목표. 실제 수행·점수 없음.

[공식 평가](criteria.md) · [추적표](traceability.md) · [평가 현장 안내](EVALUATION_GUIDE.md). 사전 설계 DRAFTED, 실제 시험 NOT_VERIFIED.

- B7-1-E01: 우리 서비스는 어떤 문제를 해결하는 서비스인가? — 추가: 일반 챗봇과 차별점은? — [reproduction](reproduction.md#b7-1-e01) — 미실시
- B7-1-E02: 사용자는 우리 서비스를 통해 어떤 가치를 얻는가? — 추가: 가치는 어떻게 검증? — [reproduction](reproduction.md#b7-1-e02) — 미실시
- B7-1-E03: 현재 기술 스택을 선택한 합리적인 근거가 있는가? — 추가: 권장과 필수 차이? — [reproduction](reproduction.md#b7-1-e03) — 미실시
- B7-1-E04: 다른 대안과 비교했을 때 현재 기술을 선택한 이유는 무엇인가? — 추가: 왜 PostgreSQL이 아닌가? — [reproduction](reproduction.md#b7-1-e04) — 미실시
- B7-1-E05: 현재 코드 및 시스템 구조는 사용자 증가를 감당할 수 있는가? — 추가: 동시 사용자 수는? — [reproduction](reproduction.md#b7-1-e05) — 미실시
- B7-1-E06: 감당하기 어려워지는 지점은 어디인가? — 추가: CPU만 보면 되나? — [reproduction](reproduction.md#b7-1-e06) — 미실시
- B7-1-E07: 한계에 도달했을 때 어떤 구조로 확장하거나 변경할 수 있는가? — 추가: 인스턴스 두 대면 충분? — [reproduction](reproduction.md#b7-1-e07) — 미실시
- B7-1-E08: 캐시정책이 적절하게 설정되어 있는가? — 추가: 모든 응답을 캐시하면? — [reproduction](reproduction.md#b7-1-e08) — 미실시
- B7-1-E09: 배포시 사용자가 예전 캐시된 페이지를 보고 있다면 어떻게 무효화 할 수 있을까? — 추가: 강력 새로고침만으로 충분? — [reproduction](reproduction.md#b7-1-e09) — 미실시
- B7-1-E10: 외부 서비스(AI API 등)에 장애가 발생하면 우리 서비스는 어떻게 동작하는가? — 추가: 모의 시험과 실제 API 시험 차이? — [reproduction](reproduction.md#b7-1-e10) — 미실시
- B7-1-E11: `429 Too Many Requests`가 발생하면 어떻게 처리하는가? — 추가: 재시도하면 항상 성공? — [reproduction](reproduction.md#b7-1-e11) — 미실시
- B7-1-E12: 외부 서비스가 응답하지 않으면 얼마나 기다린 후 요청을 중단하는가? — 추가: 연결/읽기 타임아웃 차이? — [reproduction](reproduction.md#b7-1-e12) — 미실시
- B7-1-E13: Timeout, Retry, Fallback 정책은 어떻게 구성되어 있는가? — 추가: 모든 실패를 재시도? — [reproduction](reproduction.md#b7-1-e13) — 미실시
- B7-1-E14: 다른 외부서비스로 쉽게 교체가 가능한 구조인가? — 추가: 완전히 쉽게 교체 가능? — [reproduction](reproduction.md#b7-1-e14) — 미실시
- B7-1-E15: 서비스 장애가 발생했을 때 로그를 기반으로 원인을 파악하고 복구할 수 있는가? — 추가: 오류 로그 한 줄만으로 원인 확정? — [reproduction](reproduction.md#b7-1-e15) — 미실시
- B7-1-E16: 로그는 어디에, 어떤 형식으로 저장하는가? — 추가: 질문 원문·키를 모두 기록? — [reproduction](reproduction.md#b7-1-e16) — 미실시
- B7-1-E17: 어떤 수준의 로그를 남겨야 하는가? — 추가: DEBUG를 운영에서 계속 켜면? — [reproduction](reproduction.md#b7-1-e17) — 미실시
- B7-1-E18: DB 또는 백엔드 서버에 장애가 발생하면 서비스는 어떻게 동작하는가? — 추가: AI 응답 후 DB 실패라면? — [reproduction](reproduction.md#b7-1-e18) — 미실시
- B7-1-E19: DB 또는 서버에 장애가 발생할 수 있는 주요 원인은 무엇인가? — 추가: 원인 후보와 실제 원인은? — [reproduction](reproduction.md#b7-1-e19) — 미실시
- B7-1-E20: 장애 발생 후 어떻게 감지하고 복구하는가? — 추가: 자동 재시작만으로 충분? — [reproduction](reproduction.md#b7-1-e20) — 미실시
- B7-1-E21: 인증(Authentication)과 인가(Authorization)는 어떻게 처리하는가? — 추가: 화면 버튼만 숨기면 인가인가? — [reproduction](reproduction.md#b7-1-e21) — 미실시
- B7-1-E22: 동일한 사용자가 여러 기기에서 동시에 접속하면 어떻게 처리하는가? — 추가: 한 기기 로그아웃하면 모두 종료? — [reproduction](reproduction.md#b7-1-e22) — 미실시
- B7-1-E23: 악의적인 사용자 입력은 어떻게 검증하고 차단하는가? — 추가: 클라이언트 검증만 충분? — [reproduction](reproduction.md#b7-1-e23) — 미실시
- B7-1-E24: 쿠키가 위변조되면 어떻게 탐지하고 대응하는가? — 추가: 서명은 암호화인가? — [reproduction](reproduction.md#b7-1-e24) — 미실시
- B7-1-E25: 응답 시간이 길어질 경우 사용자에게 진행 상태를 어떻게 안내하는가? — 추가: 로딩 표시가 계속 남으면? — [reproduction](reproduction.md#b7-1-e25) — 미실시
- B7-1-E26: 오류가 발생했을 때 사용자에게 어떤 정보를 제공하는가? — 추가: 사용자에게 스택 트레이스 제공? — [reproduction](reproduction.md#b7-1-e26) — 미실시
- B7-1-E27: 클라이언트의 네트워크가 느리거나 연결이 끊어지면 어떻게 처리하는가? — 추가: 연결 끊김은 서버 작업 종료를 뜻하나? — [reproduction](reproduction.md#b7-1-e27) — 미실시
- B7-1-E28: 요청 실패 후 사용자가 안전하게 다시 시도할 수 있는가? — 추가: 멱등성이란? — [reproduction](reproduction.md#b7-1-e28) — 미실시
- B7-1-E29: UI/UX를 고려했는가? — 추가: 예쁜 화면만 UX인가? — [reproduction](reproduction.md#b7-1-e29) — 미실시
- B7-1-E30: 서비스 목적에 맞는 UI/UX인가? — 추가: 기능이 많을수록 좋은가? — [reproduction](reproduction.md#b7-1-e30) — 미실시
- B7-1-E31: UI와 UX의 차이는? — 추가: 응답 속도는 UI인가 UX인가? — [reproduction](reproduction.md#b7-1-e31) — 미실시
- B7-1-E32: `await` 키워드는 무엇을 의미하는가? — 추가: await는 스레드를 생성하나? — [reproduction](reproduction.md#b7-1-e32) — 미실시
- B7-1-E33: 비동기 처리는 어떤 원리로 동작하는가? — 추가: 비동기는 병렬인가? — [reproduction](reproduction.md#b7-1-e33) — 미실시
- B7-1-E34: 이벤트 루프(Event Loop)는 무엇인가? — 추가: CPU 작업은 어떻게? — [reproduction](reproduction.md#b7-1-e34) — 미실시
- B7-1-E35: 웹 표준과 접근성 기준을 준수하고 있는가? — 추가: 자동 도구만으로 전체 접근성 보장? — [reproduction](reproduction.md#b7-1-e35) — 미실시
- B7-1-E36: 키보드의 `Tab` 키만으로 모든 주요 기능과 버튼에 접근할 수 있는가? — 추가: Tab 순서가 자연스럽지 않으면? — [reproduction](reproduction.md#b7-1-e36) — 미실시
- B7-1-E37: 오픈그래프, 파비콘이 설정되어 있는가? — 추가: 오픈그래프가 검색 엔진 전체 최적화를 보장? — [reproduction](reproduction.md#b7-1-e37) — 미실시
- B7-1-E38: 다국어처리는 어떤식으로 처리했는가? — 추가: AI의 다국어 응답과 UI 번역은 같은가? — [reproduction](reproduction.md#b7-1-e38) — 미실시
- B7-1-E39: 현재 코드 구조를 다른 개발자가 쉽게 이해할 수 있는가? — 추가: 문서만 있으면 유지보수 가능? — [reproduction](reproduction.md#b7-1-e39) — 미실시
- B7-1-E40: 새로운 작업자가 코드베이스를 빠르게 파악하고 수정할 수 있는가? — 추가: 설정값은 어떻게 공유? — [reproduction](reproduction.md#b7-1-e40) — 미실시
- B7-1-E41: 각 모듈의 책임과 의존관계가 명확하게 분리되어 있는가? — 추가: 분리 자체가 목적? — [reproduction](reproduction.md#b7-1-e41) — 미실시
- B7-1-E42: 불필요한 API요청이 있는가? — 추가: 모든 중복 제거가 안전? — [reproduction](reproduction.md#b7-1-e42) — 미실시
- B7-1-E43: LLM 답변 품질을 개선하기 위해 어떤 노력을 했는가? — 추가: 문맥을 무한히 넣으면? — [reproduction](reproduction.md#b7-1-e43) — 미실시
- B7-1-E44: 답변품질을 정량적으로 혹은 정성적으로 측정하기 위해 어떤 방법을 사용했는가? — 추가: LLM 자체 평가만으로 충분? — [reproduction](reproduction.md#b7-1-e44) — 미실시
- B7-1-E45: 도커와 VM의 차이는? — 추가: 컨테이너가 VM보다 항상 안전? — [reproduction](reproduction.md#b7-1-e45) — 미실시
- B7-1-E46: 서비스 전체적인 흐름을 그림으로 설명할 수 있는가? — 추가: AI 응답과 DB 저장 순서는? — [reproduction](reproduction.md#b7-1-e46) — 미실시
- B7-1-E47: 타임존처리는 어떻게 고려했는가? — 추가: 시간대 없는 시각의 문제? — [reproduction](reproduction.md#b7-1-e47) — 미실시
