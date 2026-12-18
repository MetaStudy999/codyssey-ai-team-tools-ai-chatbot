# 제품 소스 안내

- [frontend](frontend/): 기존 15개 HTML/CSS/JavaScript 화면 파일. URL과 파일 이름 유지.
- [backend/chatbot](backend/chatbot/): FastAPI 요청, 인증, 업무 규칙, AI 어댑터, SQLite 접근.
- 저장소 루트 chatbot/__init__.py는 기존 `python -m uvicorn chatbot.app:create_app --factory` 실행을 위한 호환 경로일 뿐이며 실제 구현을 중복 보관하지 않는다.
- 과거 교안·증거의 `chatbot/web/<파일>`은 현재 `src/frontend/<파일>`, `chatbot/<모듈>.py`는 `src/backend/chatbot/<모듈>.py`에 있다. 과거 그대로 확인하려면 기준 커밋 c6ea5984를 선택한다.
- `backup/`은 기존 보관 자료다. 실행 코드 폴더 안에 보관 자료를 복제하지 않는다.
