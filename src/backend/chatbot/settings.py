"""환경 변수에서 실행 설정을 읽고 안전 조건을 검사한다."""

import math
import os
from dataclasses import dataclass, field
from pathlib import Path
from urllib.parse import urlsplit

import httpx
from dotenv import dotenv_values


@dataclass(frozen=True)
class Settings:
    """서비스의 실행 설정 및 보호 한도를 나타내는 불변 모델."""

    db_path: Path
    session_seconds: int = 900
    mode: str = "mock"
    deadline: float = 10
    endpoint: str = ""
    model: str = ""
    key: str = field(default="", repr=False)
    live_max_calls: int = 0
    live_user_ids: tuple[int, ...] = ()
    admin_managed: bool = False
    admin_setup_token: str = field(default="", repr=False)
    membership_enabled: bool = False
    demo_mode: bool = False
    browser_idle_seconds: int = 1800
    browser_absolute_seconds: int = 28800
    fallback_enabled: bool = False

    @property
    def key_ready(self):
        """키 형식만 확인한다. 실제 인증이나 잔여 한도는 검사하지 않는다."""
        return bool(
            self.key
            and self.key.isascii()
            and self.key.isprintable()
            and not any(char.isspace() for char in self.key)
        )

    def __post_init__(self):
        """모드, 호출 상한, 세션 및 외부 연결 설정을 검증한다."""
        if self.membership_enabled and not self.admin_managed:
            raise ValueError('Membership requires CHAT_ADMIN_MANAGED=YES')
        if self.demo_mode and self.mode != 'mock':
            raise ValueError('Demo accounts require AI_MODE=mock')
        if self.mode not in {"mock", "live"}:
            raise ValueError("AI_MODE must be mock or live")
        if not math.isfinite(self.deadline) or not 0 < self.deadline <= 30:
            raise ValueError(
                "AI_TIMEOUT_SECONDS must be greater than 0 and at most 30"
            )
        if not 1 <= self.session_seconds <= 86400:
            raise ValueError(
                "CHAT_SESSION_SECONDS must be between 1 and 86400"
            )
        if (
            not 1
            <= self.browser_idle_seconds
            <= self.browser_absolute_seconds
            <= 86400
        ):
            raise ValueError(
                'Browser idle and absolute session limits must be between 1'
                ' and 86400'
            )
        if (
            self.live_max_calls < 0
            or self.live_max_calls > 100
            or any(uid <= 0 for uid in self.live_user_ids)
        ):
            raise ValueError("Invalid live trial limits")
        if self.admin_setup_token and (
            len(self.admin_setup_token) < 32 or not self.admin_managed
        ):
            raise ValueError(
                "Admin setup requires managed mode and a strong setup token"
            )
        if self.live_max_calls and (
            (not self.live_user_ids and not self.admin_managed)
            or self.mode != "live"
            or self.endpoint != "https://api.openai.com/v1/chat/completions"
            or self.model != "gpt-6-luna"
        ):
            raise ValueError(
                "Guarded live mode requires approved endpoint, model and"
                " user IDs"
            )
        if self.mode == "live":
            message = (
                "AI_API_URL must be a valid HTTPS endpoint without"
                " credentials, query, or fragment"
            )
            try:
                url = urlsplit(self.endpoint)
                port = url.port
                httpx.URL(self.endpoint)
            except (ValueError, httpx.InvalidURL):
                raise ValueError(message) from None
            if (
                url.scheme != "https"
                or not url.hostname
                or url.username is not None
                or port == 0
                or "?" in self.endpoint
                or "#" in self.endpoint
                or any(
                    char.isspace() or not char.isprintable()
                    for char in self.endpoint
                )
            ):
                raise ValueError(message)
            if not self.model.strip() or (
                not self.key_ready and not self.fallback_enabled
            ):
                raise ValueError(
                    "AI_MODEL and AI_API_KEY are required in live mode"
                )

    @classmethod
    def from_env(cls):
        """환경 변수와 .env 파일을 읽어 검증된 설정을 만든다."""
        config = {**dotenv_values(".env", interpolate=False), **os.environ}
        try:
            session_seconds = int(config.get("CHAT_SESSION_SECONDS") or "900")
            deadline = float(config.get("AI_TIMEOUT_SECONDS") or "10")
        except ValueError:
            raise ValueError(
                "Session and AI timeouts must be numeric"
            ) from None
        mode = config.get("AI_MODE") or "mock"
        managed = config.get("CHAT_ADMIN_MANAGED") == "YES"
        if mode == "live":
            try:
                limit = int(config.get("AI_LIVE_MAX_CALLS", ""))
                raw_ids = config.get("AI_LIVE_USER_IDS", "").strip()
                user_ids = (
                    ()
                    if managed
                    else tuple(int(x.strip()) for x in raw_ids.split(","))
                )
            except ValueError:
                raise ValueError(
                    "Live mode requires explicit call cap and approved"
                    " user IDs"
                ) from None
            if (
                not 1 <= limit <= 100
                or (not user_ids and not managed)
                or config.get("AI_LIVE_APPROVED") != "YES"
            ):
                raise ValueError(
                    "Live mode requires approval and a lifetime cap of 1 to"
                    " 100 calls"
                )
        else:
            limit, user_ids = 0, ()
        return cls(
            db_path=Path(config.get("CHAT_DB_PATH") or "data/chatbot.sqlite3"),
            session_seconds=session_seconds,
            mode=mode,
            live_max_calls=limit,
            live_user_ids=user_ids,
            admin_managed=managed,
            admin_setup_token=config.get("CHAT_ADMIN_SETUP_TOKEN") or "",
            membership_enabled=config.get('MEMBERSHIP_ENABLED') == 'YES',
            demo_mode=config.get('APP_ENV') in {'demo', 'test'},
            deadline=deadline,
            endpoint=config.get("AI_API_URL") or "",
            model=config.get("AI_MODEL") or "",
            key=config.get("AI_API_KEY") or "",
            fallback_enabled=config.get("AI_FALLBACK_ENABLED") == "YES",
        )
