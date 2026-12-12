import math
import os
from dataclasses import dataclass, field
from pathlib import Path
from urllib.parse import urlsplit

import httpx
from dotenv import dotenv_values


@dataclass(frozen=True)
class Settings:
    db_path: Path
    session_seconds: int = 900
    mode: str = "mock"
    deadline: float = 10
    endpoint: str = ""
    model: str = ""
    key: str = field(default="", repr=False)

    def __post_init__(self):
        if self.mode not in {"mock", "live"}:
            raise ValueError("AI_MODE must be mock or live")
        if not math.isfinite(self.deadline) or not 0 < self.deadline <= 30:
            raise ValueError("AI_TIMEOUT_SECONDS must be greater than 0 and at most 30")
        if not 1 <= self.session_seconds <= 86400:
            raise ValueError("CHAT_SESSION_SECONDS must be between 1 and 86400")
        if self.mode == "live":
            message = "AI_API_URL must be a valid HTTPS endpoint without credentials, query, or fragment"
            try:
                url = urlsplit(self.endpoint)
                port = url.port
                httpx.URL(self.endpoint)
            except (ValueError, httpx.InvalidURL):
                raise ValueError(message) from None
            if (url.scheme != "https" or not url.hostname or url.username is not None or port == 0
                    or "?" in self.endpoint or "#" in self.endpoint
                    or any(char.isspace() or not char.isprintable() for char in self.endpoint)):
                raise ValueError(message)
            if (not self.model.strip() or not self.key or not self.key.isascii()
                    or not self.key.isprintable() or any(char.isspace() for char in self.key)):
                raise ValueError("AI_MODEL and AI_API_KEY are required in live mode")

    @classmethod
    def from_env(cls):
        config = {**dotenv_values(".env", interpolate=False), **os.environ}
        try:
            session_seconds = int(config.get("CHAT_SESSION_SECONDS") or "900")
            deadline = float(config.get("AI_TIMEOUT_SECONDS") or "10")
        except ValueError:
            raise ValueError("Session and AI timeouts must be numeric") from None
        return cls(
            db_path=Path(config.get("CHAT_DB_PATH") or "data/chatbot.sqlite3"),
            session_seconds=session_seconds,
            mode=config.get("AI_MODE") or "mock",
            deadline=deadline,
            endpoint=config.get("AI_API_URL") or "",
            model=config.get("AI_MODEL") or "",
            key=config.get("AI_API_KEY") or "",
        )
