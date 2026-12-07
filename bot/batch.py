from __future__ import annotations

import asyncio
import time
import uuid
from dataclasses import dataclass, field
from typing import Awaitable, Callable


@dataclass
class FileItem:
    message_id: int
    file_id: str
    file_name: str
    ext: str
    category: str  # "image" | "pdf" | "office" | "audio" | "video"


@dataclass
class CompletedBatch:
    batch_id: str
    user_id: int
    chat_id: int
    category: str
    items: list[FileItem]
    created_at: float = field(default_factory=time.time)


@dataclass
class _PendingBuffer:
    user_id: int
    chat_id: int
    category: str
    items: list[FileItem] = field(default_factory=list)
    timer_task: asyncio.Task | None = None


class BatchManager:
    """
    Collects single or sequential files/photos from a user without menus.
    Waits `wait_seconds` after the last file, sorts items by Telegram message_id
    so the exact user-sent order is preserved, then triggers `on_ready(batch)`.
    Bounded in memory (`max_entries`) so high traffic never leaks RAM.
    """

    def __init__(
        self,
        wait_seconds: float = 1.6,
        ttl_seconds: int = 1800,
        max_entries: int = 500,
    ) -> None:
        self.wait_seconds = wait_seconds
        self.ttl_seconds = ttl_seconds
        self.max_entries = max_entries
        self._pending: dict[int, _PendingBuffer] = {}
        self._completed: dict[str, CompletedBatch] = {}

    async def add_item(
        self,
        user_id: int,
        chat_id: int,
        item: FileItem,
        on_ready: Callable[[CompletedBatch], Awaitable[None]],
    ) -> None:
        self._cleanup_expired()

        existing = self._pending.get(user_id)
        if existing and existing.category != item.category:
            if existing.timer_task and not existing.timer_task.done():
                existing.timer_task.cancel()
            await self._flush(user_id, on_ready)
            existing = None

        if existing is None:
            existing = _PendingBuffer(
                user_id=user_id,
                chat_id=chat_id,
                category=item.category,
            )
            self._pending[user_id] = existing

        existing.items.append(item)

        if existing.timer_task and not existing.timer_task.done():
            existing.timer_task.cancel()

        existing.timer_task = asyncio.create_task(
            self._delayed_flush(user_id, on_ready)
        )

    async def _delayed_flush(
        self,
        user_id: int,
        on_ready: Callable[[CompletedBatch], Awaitable[None]],
    ) -> None:
        try:
            await asyncio.sleep(self.wait_seconds)
            await self._flush(user_id, on_ready)
        except asyncio.CancelledError:
            pass

    async def _flush(
        self,
        user_id: int,
        on_ready: Callable[[CompletedBatch], Awaitable[None]],
    ) -> None:
        buf = self._pending.pop(user_id, None)
        if not buf or not buf.items:
            return

        ordered_items = sorted(buf.items, key=lambda x: x.message_id)
        batch_id = uuid.uuid4().hex[:10]
        batch = CompletedBatch(
            batch_id=batch_id,
            user_id=buf.user_id,
            chat_id=buf.chat_id,
            category=buf.category,
            items=ordered_items,
        )
        self._completed[batch_id] = batch
        self._cleanup_expired()
        await on_ready(batch)

    def get_batch(self, batch_id: str) -> CompletedBatch | None:
        self._cleanup_expired()
        return self._completed.get(batch_id)

    def _cleanup_expired(self) -> None:
        now = time.time()
        expired = [
            bid
            for bid, b in self._completed.items()
            if (now - b.created_at) > self.ttl_seconds
        ]
        for bid in expired:
            self._completed.pop(bid, None)

        if len(self._completed) > self.max_entries:
            oldest = sorted(self._completed.items(), key=lambda kv: kv[1].created_at)
            for bid, _ in oldest[: len(self._completed) - self.max_entries]:
                self._completed.pop(bid, None)
