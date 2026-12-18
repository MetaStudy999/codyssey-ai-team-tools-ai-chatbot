# B7-1 포트폴리오 요약

학습자가 브라우저에서 질문을 이어 묻고 자신의 대화를 다시 볼 수 있는 AI 챗봇을 만들었다. FastAPI로 인증과 HTTP 경계를 구성하고, SQLite에 사용자별 대화를 보관한다. 서버의 HTTPX 어댑터는 최근 대화의 문맥과 현재 질문으로 요청을 구성한다. 비동기 외부 요청의 기한을 설정하고 요청 ID를 사용해 응답 실패부터 데이터 저장 결과까지 연결한다. [기술 문서](../service.md) · [실제 화면](../evidence/mission-next-20261212-02-browser.png)

로컬 시험은 19/19를 통과했다. Chromium에서 로그인·후속 질문·개인 기록 조회를 확인했고, 모의 제공자를 사용하는 루프백 HTTPS 시험에서 429, 504, 인증서 거부와 복구를 확인했다. 47개 평가 항목 중 29개에 로컬·모의 통과 근거가 있고 18개는 미검증이다. [실제 시험 결과](../evidence/mission-next-20261212-02.md) · [문항별 근거](../evaluation/product-review.md)

AI 제공자의 최초 설정 검증에서 잘못된 포트가 통과하는 문제를 발견했다. 주소 검증을 시작 시점으로 이동했고, 429의 날짜 형식 대기 시간을 웹에서 읽기 쉬운 초로 환산한다. 해당 기능은 모의 제공자에게 실제 로컬 TLS 요청을 보내 확인했다. [검증한 제품 커밋](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/commit/ef81d2cdc0f47e225933b72eaf93e3a118214556)

현재는 한국어 UI와 단일 워커를 검증했다. 실제 모델 품질, 외부 접속, 운영 부하, 팀 PR과 개인별 기여는 미입증이다. 구현·검증 기록은 이 작업에서 사용한 Codex 세션의 결과이며, 학습자 본인 기여를 주장하려면 검토한 커밋·PR·독립 실행 근거를 따로 연결한다. 공개 범위 확대 전에 교육 자료와 근거의 공개 권한을 확인한다. [외부 검증 절차](../evaluation/external-verification.md) · [프로젝트 브랜치](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/tree/mission/b7-1-dev-20261212-01)
