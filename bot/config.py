from __future__ import annotations

import os
from dataclasses import dataclass
from dotenv import load_dotenv

load_dotenv()


@dataclass(frozen=True)
class Config:
    bot_token: str
    database_url: str
    groq_api_key: str
    admin_ids: tuple[int, ...]
    port: int = 7860
    max_file_size_mb: int = 20
    batch_wait_seconds: float = 1.6

    @property
    def max_file_size_bytes(self) -> int:
        return self.max_file_size_mb * 1024 * 1024


def load_config() -> Config:
    bot_token = os.getenv("BOT_TOKEN", "").strip()
    if not bot_token:
        raise ValueError("BOT_TOKEN muhit o'zgaruvchisi (.env) topilmadi!")

    raw_admins = os.getenv("ADMIN_IDS", "").strip()
    admin_ids: list[int] = []
    if raw_admins:
        for part in raw_admins.split(","):
            part = part.strip()
            if part.isdigit():
                admin_ids.append(int(part))

    return Config(
        bot_token=bot_token,
        database_url=os.getenv("DATABASE_URL", "").strip(),
        groq_api_key=os.getenv("GROQ_API_KEY", "").strip(),
        admin_ids=tuple(admin_ids),
        port=int(os.getenv("PORT", "7860")),
        max_file_size_mb=int(os.getenv("MAX_FILE_SIZE_MB", "20")),
        batch_wait_seconds=float(os.getenv("BATCH_WAIT_SECONDS", "1.6")),
    )
