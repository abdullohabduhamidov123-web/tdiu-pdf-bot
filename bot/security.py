from __future__ import annotations

import time
from collections import deque
from datetime import datetime, timezone
from typing import Any, Awaitable, Callable

from aiogram import BaseMiddleware
from aiogram.types import CallbackQuery, Message, TelegramObject

from bot.config import Config
from bot.db import Database
from bot.locales import t


class RateLimiter:
    """
    In-memory per-user protection against spam, button-mashing, and API quota abuse.
    - Burst limit: max `max_per_minute` conversions per 60s window
    - Concurrency lock: 1 active heavy job per user at a time
    - Daily STT limit: max `stt_daily_limit` Groq Whisper calls per user per UTC day
    - Admins bypass limits automatically.
    """

    def __init__(
        self,
        admin_ids: tuple[int, ...] = (),
        max_per_minute: int = 8,
        stt_daily_limit: int = 15,
        max_tracked_users: int = 2000,
    ) -> None:
        self.admin_ids = set(admin_ids)
        self.max_per_minute = max_per_minute
        self.stt_daily_limit = stt_daily_limit
        self.max_tracked_users = max_tracked_users
        self._hits: dict[int, deque[float]] = {}
        self._active_users: set[int] = set()
        self._stt_daily: dict[tuple[int, str], int] = {}

    def is_admin(self, user_id: int) -> bool:
        return user_id in self.admin_ids

    def _prune(self, now: float) -> None:
        if len(self._hits) > self.max_tracked_users:
            stale = [uid for uid, dq in self._hits.items() if not dq or (now - dq[-1]) > 120]
            for uid in stale:
                self._hits.pop(uid, None)
        today = datetime.now(timezone.utc).strftime("%Y-%m-%d")
        if len(self._stt_daily) > self.max_tracked_users:
            old_keys = [k for k in self._stt_daily if k[1] != today]
            for k in old_keys:
                self._stt_daily.pop(k, None)

    def check_and_acquire(self, user_id: int, action: str) -> str | None:
        """
        Returns None if allowed (and marks user active), or a locale error key if blocked:
        - 'job_in_progress'
        - 'rate_limited'
        - 'stt_daily_limit'
        """
        if self.is_admin(user_id):
            return None

        now = time.time()
        self._prune(now)

        if user_id in self._active_users:
            return "job_in_progress"

        dq = self._hits.setdefault(user_id, deque())
        while dq and (now - dq[0]) > 60.0:
            dq.popleft()
        if len(dq) >= self.max_per_minute:
            return "rate_limited"

        if action == "stt":
            today = datetime.now(timezone.utc).strftime("%Y-%m-%d")
            key = (user_id, today)
            if self._stt_daily.get(key, 0) >= self.stt_daily_limit:
                return "stt_daily_limit"
            self._stt_daily[key] = self._stt_daily.get(key, 0) + 1

        dq.append(now)
        self._active_users.add(user_id)
        return None

    def release(self, user_id: int) -> None:
        self._active_users.discard(user_id)


class BanMiddleware(BaseMiddleware):
    """Blocks banned users from interacting with the bot before any handler runs."""

    def __init__(self, db: Database, config: Config) -> None:
        self.db = db
        self.admin_ids = set(config.admin_ids)

    async def __call__(
        self,
        handler: Callable[[TelegramObject, dict[str, Any]], Awaitable[Any]],
        event: TelegramObject,
        data: dict[str, Any],
    ) -> Any:
        user = getattr(event, "from_user", None)
        if user and user.id not in self.admin_ids:
            if await self.db.is_user_banned(user.id):
                lang = await self.db.get_language(user.id)
                if isinstance(event, CallbackQuery):
                    await event.answer(t(lang, "user_banned"), show_alert=True)
                elif isinstance(event, Message):
                    await event.answer(t(lang, "user_banned"))
                return None
        return await handler(event, data)
