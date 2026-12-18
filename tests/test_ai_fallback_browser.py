"""Chromium exercise of the real frontend and an isolated in-memory provider."""
import json
import socket
import threading
import time
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

import httpx
import uvicorn
from playwright.sync_api import expect, sync_playwright

from chatbot.app import create_app
from chatbot.settings import Settings


class ResponseFallbackBrowserTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        directory = cls.enterClassContext(TemporaryDirectory())
        cls.attempts = []

        def provider(request):
            question = json.loads(request.content)["messages"][-1]["content"]
            cls.attempts.append(question)
            if question == "fixture failure":
                return httpx.Response(401)
            return httpx.Response(200, json={"choices": [{"message": {"content": "fixture live answer"}}]})

        settings = Settings(Path(directory) / "chat.sqlite3", mode="live",
                            endpoint="https://api.openai.com/v1/chat/completions",
                            model="gpt-6-luna", key="fixture-only",
                            live_max_calls=2, live_user_ids=(1,), fallback_enabled=True)
        app = create_app(settings, transport=httpx.MockTransport(provider))
        listener = cls.enterClassContext(socket.socket())
        listener.bind(("127.0.0.1", 0))
        cls.url = f"http://127.0.0.1:{listener.getsockname()[1]}"
        server = uvicorn.Server(uvicorn.Config(app, log_config=None, access_log=False))
        thread = threading.Thread(target=server.run, kwargs={"sockets": [listener]}, daemon=True)
        thread.start()

        def stop():
            server.should_exit = True
            thread.join(timeout=5)

        cls.addClassCleanup(stop)
        deadline = time.monotonic() + 5
        while not server.started and thread.is_alive() and time.monotonic() < deadline:
            time.sleep(0.01)
        if not server.started:
            raise RuntimeError("Loopback fixture failed to start")
        playwright = cls.enterClassContext(sync_playwright())
        cls.browser = cls.enterClassContext(playwright.chromium.launch())

    def test_auto_then_ai_then_history(self):
        page = self.enterContext(self.browser.new_page(viewport={"width": 375, "height": 800}))
        errors = []
        page.on("pageerror", lambda error: errors.append(str(error)))
        self.assertEqual(page.goto(self.url).status, 200)
        page.locator("#auth").get_by_label("사용자 이름", exact=True).fill("fallback-fixture")
        page.locator("#password").fill("browser-fixture-password")
        page.get_by_role("button", name="회원가입").click()
        page.locator("#signup-password").fill("browser-fixture-password")
        page.locator("#signup-confirm").fill("browser-fixture-password")
        page.get_by_role("button", name="가입 완료").click()
        expect(page.get_by_role("status")).to_contain_text("가입 완료")
        page.locator("#password").fill("browser-fixture-password")
        page.get_by_role("button", name="로그인", exact=True).click()
        expect(page.get_by_role("status")).to_have_text("로그인했습니다.")
        mode = page.locator("#mode-label")
        expect(mode).to_have_text("인공지능 응답 대기")
        for question, source, label in (("fixture failure", "automatic", "자동 응답"),
                                        ("fixture recovery", "ai", "인공지능 응답")):
            page.locator("#ask").get_by_label("질문", exact=True).fill(question)
            page.get_by_role("button", name="보내기").click()
            expect(mode).to_have_attribute("data-response-source", source)
            expect(mode).to_have_text(label)
            expect(page.get_by_role("status")).to_contain_text(label + "을 저장했습니다.")
            expect(page.locator("#history")).to_contain_text("[" + label + "]")
        page.locator("#refresh").click()
        expect(page.locator("#history")).to_contain_text("[자동 응답]")
        expect(page.locator("#history")).to_contain_text("[인공지능 응답]")
        self.assertEqual(self.attempts, ["fixture failure", "fixture recovery"])
        self.assertEqual(errors, [])


if __name__ == "__main__":
    unittest.main()
