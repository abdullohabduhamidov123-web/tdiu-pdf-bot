from __future__ import annotations

import time
import uuid
from dataclasses import dataclass, field


@dataclass
class SentResult:
    res_id: str
    user_id: int
    chat_id: int
    message_id: int
    file_id: str
    file_name: str
    media_type: str  # "document" | "audio" | "video"
    created_at: float = field(default_factory=time.time)


class ResultStore:
    """
    Bounded in-memory TTL store for recently delivered files so users can
    rename the output file or add a custom caption with 1 tap without leaking RAM.
    """

    def __init__(self, ttl_seconds: int = 1800, max_entries: int = 500) -> None:
        self.ttl_seconds = ttl_seconds
        self.max_entries = max_entries
        self._items: dict[str, SentResult] = {}

    def save(
        self,
        user_id: int,
        chat_id: int,
        message_id: int,
        file_id: str,
        file_name: str,
        media_type: str = "document",
    ) -> str:
        self._cleanup()
        res_id = uuid.uuid4().hex[:10]
        self._items[res_id] = SentResult(
            res_id=res_id,
            user_id=user_id,
            chat_id=chat_id,
            message_id=message_id,
            file_id=file_id,
            file_name=file_name,
            media_type=media_type,
        )
        return res_id

    def get(self, res_id: str) -> SentResult | None:
        self._cleanup()
        return self._items.get(res_id)

    def _cleanup(self) -> None:
        now = time.time()
        expired = [k for k, v in self._items.items() if (now - v.created_at) > self.ttl_seconds]
        for k in expired:
            self._items.pop(k, None)
        if len(self._items) > self.max_entries:
            oldest = sorted(self._items.items(), key=lambda kv: kv[1].created_at)
            for k, _ in oldest[: len(self._items) - self.max_entries]:
                self._items.pop(k, None)
