from __future__ import annotations

import logging
import sqlite3
from dataclasses import dataclass
from datetime import datetime, timezone
from urllib.parse import parse_qsl, urlencode, urlparse, urlunparse

logger = logging.getLogger(__name__)

try:
    import asyncpg  # type: ignore
except ImportError:
    asyncpg = None


@dataclass
class Stats:
    total_users: int
    today_users: int
    total_conversions: int
    today_conversions: int


def _clean_pg_dsn(dsn: str) -> str:
    """Strip query params unsupported by some asyncpg versions (e.g. channel_binding)."""
    parsed = urlparse(dsn)
    params = [(k, v) for k, v in parse_qsl(parsed.query) if k.lower() != "channel_binding"]
    return urlunparse(parsed._replace(query=urlencode(params)))


class Database:
    """
    Async database wrapper.
    - Uses Neon.tech PostgreSQL (asyncpg) when DATABASE_URL is provided.
    - Falls back to local SQLite (bot_local.db) when DATABASE_URL is empty for quick local testing.
    - Schema includes is_premium & premium_until columns for future monetization.
    """

    def __init__(self, dsn: str) -> None:
        self.dsn = dsn
        self._pool = None
        self._sqlite: sqlite3.Connection | None = None
        self._use_pg = bool(dsn and asyncpg is not None)

    async def init(self) -> None:
        if self._use_pg:
            clean_dsn = _clean_pg_dsn(self.dsn)
            last_err: Exception | None = None
            for attempt in range(1, 6):
                try:
                    self._pool = await asyncpg.create_pool(
                        dsn=clean_dsn,
                        min_size=0,
                        max_size=5,
                        max_inactive_connection_lifetime=60,
                        timeout=20,
                        command_timeout=30,
                    )
                    break
                except Exception as exc:
                    last_err = exc
                    logger.warning(
                        "Neon.tech ulanish urinishi %s/5 muvaffaqiyatsiz: %s", attempt, exc
                    )
                    if attempt == 5:
                        raise
                    import asyncio
                    await asyncio.sleep(2 * attempt)
            if self._pool is None and last_err is not None:
                raise last_err
            async with self._pool.acquire() as conn:
                await conn.execute(
                    """
                    CREATE TABLE IF NOT EXISTS users (
                        user_id BIGINT PRIMARY KEY,
                        username TEXT,
                        full_name TEXT,
                        language VARCHAR(5) NOT NULL DEFAULT 'uz',
                        is_premium BOOLEAN NOT NULL DEFAULT FALSE,
                        is_banned BOOLEAN NOT NULL DEFAULT FALSE,
                        premium_until TIMESTAMPTZ,
                        created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
                        last_active TIMESTAMPTZ NOT NULL DEFAULT NOW()
                    );
                    """
                )
                await conn.execute(
                    "ALTER TABLE users ADD COLUMN IF NOT EXISTS is_banned BOOLEAN NOT NULL DEFAULT FALSE;"
                )
                await conn.execute(
                    """
                    CREATE TABLE IF NOT EXISTS conversions (
                        id BIGSERIAL PRIMARY KEY,
                        user_id BIGINT NOT NULL REFERENCES users(user_id) ON DELETE CASCADE,
                        action TEXT NOT NULL,
                        file_count INT NOT NULL DEFAULT 1,
                        created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
                    );
                    """
                )
            logger.info("Neon.tech PostgreSQL bazasiga ulandi.")
        else:
            if self.dsn and asyncpg is None:
                logger.warning("asyncpg o'rnatilmagan, lokal SQLite ishlatiladi.")
            else:
                logger.info("DATABASE_URL bo'sh — lokal SQLite (bot_local.db) ishlatiladi.")
            self._sqlite = sqlite3.connect("bot_local.db", check_same_thread=False)
            self._sqlite.execute(
                """
                CREATE TABLE IF NOT EXISTS users (
                    user_id INTEGER PRIMARY KEY,
                    username TEXT,
                    full_name TEXT,
                    language TEXT NOT NULL DEFAULT 'uz',
                    is_premium INTEGER NOT NULL DEFAULT 0,
                    is_banned INTEGER NOT NULL DEFAULT 0,
                    premium_until TEXT,
                    created_at TEXT NOT NULL,
                    last_active TEXT NOT NULL
                );
                """
            )
            try:
                self._sqlite.execute(
                    "ALTER TABLE users ADD COLUMN is_banned INTEGER NOT NULL DEFAULT 0;"
                )
            except sqlite3.OperationalError:
                pass
            self._sqlite.execute(
                """
                CREATE TABLE IF NOT EXISTS conversions (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    user_id INTEGER NOT NULL,
                    action TEXT NOT NULL,
                    file_count INTEGER NOT NULL DEFAULT 1,
                    created_at TEXT NOT NULL
                );
                """
            )
            self._sqlite.commit()

    async def close(self) -> None:
        if self._pool is not None:
            await self._pool.close()
        if self._sqlite is not None:
            self._sqlite.close()

    async def upsert_user(
        self,
        user_id: int,
        username: str | None,
        full_name: str,
        language: str | None = None,
    ) -> str:
        """Create or update user and return their current language."""
        now_iso = datetime.now(timezone.utc).isoformat()
        if self._use_pg and self._pool:
            async with self._pool.acquire() as conn:
                if language:
                    row = await conn.fetchrow(
                        """
                        INSERT INTO users (user_id, username, full_name, language, last_active)
                        VALUES ($1, $2, $3, $4, NOW())
                        ON CONFLICT (user_id) DO UPDATE SET
                            username = EXCLUDED.username,
                            full_name = EXCLUDED.full_name,
                            language = EXCLUDED.language,
                            last_active = NOW()
                        RETURNING language;
                        """,
                        user_id,
                        username,
                        full_name,
                        language,
                    )
                else:
                    row = await conn.fetchrow(
                        """
                        INSERT INTO users (user_id, username, full_name, last_active)
                        VALUES ($1, $2, $3, NOW())
                        ON CONFLICT (user_id) DO UPDATE SET
                            username = EXCLUDED.username,
                            full_name = EXCLUDED.full_name,
                            last_active = NOW()
                        RETURNING language;
                        """,
                        user_id,
                        username,
                        full_name,
                    )
                return row["language"] if row else "uz"

        assert self._sqlite is not None
        cur = self._sqlite.cursor()
        cur.execute("SELECT language FROM users WHERE user_id = ?", (user_id,))
        row = cur.fetchone()
        if row is None:
            lang = language or "uz"
            cur.execute(
                """
                INSERT INTO users (user_id, username, full_name, language, created_at, last_active)
                VALUES (?, ?, ?, ?, ?, ?)
                """,
                (user_id, username, full_name, lang, now_iso, now_iso),
            )
            self._sqlite.commit()
            return lang

        lang = language or row[0]
        cur.execute(
            """
            UPDATE users SET username = ?, full_name = ?, language = ?, last_active = ?
            WHERE user_id = ?
            """,
            (username, full_name, lang, now_iso, user_id),
        )
        self._sqlite.commit()
        return lang

    async def get_language(self, user_id: int) -> str:
        if self._use_pg and self._pool:
            async with self._pool.acquire() as conn:
                val = await conn.fetchval(
                    "SELECT language FROM users WHERE user_id = $1;", user_id
                )
                return val or "uz"
        assert self._sqlite is not None
        cur = self._sqlite.cursor()
        cur.execute("SELECT language FROM users WHERE user_id = ?", (user_id,))
        row = cur.fetchone()
        return row[0] if row else "uz"

    async def set_language(self, user_id: int, language: str) -> None:
        if self._use_pg and self._pool:
            async with self._pool.acquire() as conn:
                await conn.execute(
                    "UPDATE users SET language = $1, last_active = NOW() WHERE user_id = $2;",
                    language,
                    user_id,
                )
            return
        assert self._sqlite is not None
        self._sqlite.execute(
            "UPDATE users SET language = ?, last_active = ? WHERE user_id = ?",
            (language, datetime.now(timezone.utc).isoformat(), user_id),
        )
        self._sqlite.commit()

    async def log_conversion(self, user_id: int, action: str, file_count: int = 1) -> None:
        if self._use_pg and self._pool:
            async with self._pool.acquire() as conn:
                await conn.execute(
                    """
                    INSERT INTO conversions (user_id, action, file_count)
                    VALUES ($1, $2, $3);
                    """,
                    user_id,
                    action,
                    file_count,
                )
            return
        assert self._sqlite is not None
        self._sqlite.execute(
            """
            INSERT INTO conversions (user_id, action, file_count, created_at)
            VALUES (?, ?, ?, ?)
            """,
            (user_id, action, file_count, datetime.now(timezone.utc).isoformat()),
        )
        self._sqlite.commit()

    async def get_stats(self) -> Stats:
        if self._use_pg and self._pool:
            async with self._pool.acquire() as conn:
                total_users = await conn.fetchval("SELECT COUNT(*) FROM users;")
                today_users = await conn.fetchval(
                    "SELECT COUNT(*) FROM users WHERE created_at >= CURRENT_DATE;"
                )
                total_conv = await conn.fetchval("SELECT COUNT(*) FROM conversions;")
                today_conv = await conn.fetchval(
                    "SELECT COUNT(*) FROM conversions WHERE created_at >= CURRENT_DATE;"
                )
                return Stats(
                    total_users=int(total_users or 0),
                    today_users=int(today_users or 0),
                    total_conversions=int(total_conv or 0),
                    today_conversions=int(today_conv or 0),
                )

        assert self._sqlite is not None
        today_prefix = datetime.now(timezone.utc).strftime("%Y-%m-%d")
        cur = self._sqlite.cursor()
        total_users = cur.execute("SELECT COUNT(*) FROM users").fetchone()[0]
        today_users = cur.execute(
            "SELECT COUNT(*) FROM users WHERE created_at LIKE ?", (f"{today_prefix}%",)
        ).fetchone()[0]
        total_conv = cur.execute("SELECT COUNT(*) FROM conversions").fetchone()[0]
        today_conv = cur.execute(
            "SELECT COUNT(*) FROM conversions WHERE created_at LIKE ?", (f"{today_prefix}%",)
        ).fetchone()[0]
        return Stats(total_users, today_users, total_conv, today_conv)

    async def get_all_user_ids(self) -> list[int]:
        if self._use_pg and self._pool:
            async with self._pool.acquire() as conn:
                rows = await conn.fetch("SELECT user_id FROM users;")
                return [int(r["user_id"]) for r in rows]
        assert self._sqlite is not None
        rows = self._sqlite.execute("SELECT user_id FROM users").fetchall()
        return [int(r[0]) for r in rows]

    async def get_recent_users(self, limit: int = 20) -> list[dict]:
        """Return most recently active users with their total conversion count."""
        if self._use_pg and self._pool:
            async with self._pool.acquire() as conn:
                rows = await conn.fetch(
                    """
                    SELECT u.user_id, u.username, u.full_name, u.language,
                           u.created_at, u.last_active,
                           COUNT(c.id) AS conv_count
                    FROM users u
                    LEFT JOIN conversions c ON c.user_id = u.user_id
                    GROUP BY u.user_id
                    ORDER BY u.last_active DESC
                    LIMIT $1;
                    """,
                    limit,
                )
                return [
                    {
                        "user_id": int(r["user_id"]),
                        "username": r["username"] or "",
                        "full_name": r["full_name"] or "",
                        "language": r["language"] or "uz",
                        "created_at": r["created_at"].strftime("%Y-%m-%d %H:%M") if r["created_at"] else "",
                        "last_active": r["last_active"].strftime("%Y-%m-%d %H:%M") if r["last_active"] else "",
                        "conv_count": int(r["conv_count"] or 0),
                    }
                    for r in rows
                ]

        assert self._sqlite is not None
        rows = self._sqlite.execute(
            """
            SELECT u.user_id, u.username, u.full_name, u.language,
                   u.created_at, u.last_active,
                   COUNT(c.id) AS conv_count
            FROM users u
            LEFT JOIN conversions c ON c.user_id = u.user_id
            GROUP BY u.user_id
            ORDER BY u.last_active DESC
            LIMIT ?;
            """,
            (limit,),
        ).fetchall()
        return [
            {
                "user_id": int(r[0]),
                "username": r[1] or "",
                "full_name": r[2] or "",
                "language": r[3] or "uz",
                "created_at": str(r[4])[:16].replace("T", " "),
                "last_active": str(r[5])[:16].replace("T", " "),
                "conv_count": int(r[6] or 0),
            }
            for r in rows
        ]

    async def get_top_actions(self, limit: int = 12) -> list[tuple[str, int]]:
        """Return most frequently used bot operations."""
        if self._use_pg and self._pool:
            async with self._pool.acquire() as conn:
                rows = await conn.fetch(
                    """
                    SELECT action, COUNT(*) AS cnt
                    FROM conversions
                    GROUP BY action
                    ORDER BY cnt DESC
                    LIMIT $1;
                    """,
                    limit,
                )
                return [(str(r["action"]), int(r["cnt"])) for r in rows]

        assert self._sqlite is not None
        rows = self._sqlite.execute(
            """
            SELECT action, COUNT(*) AS cnt
            FROM conversions
            GROUP BY action
            ORDER BY cnt DESC
            LIMIT ?;
            """,
            (limit,),
        ).fetchall()
        return [(str(r[0]), int(r[1])) for r in rows]

    async def get_all_users_for_export(self) -> list[dict]:
        """Return all users with stats for CSV/Excel export."""
        return await self.get_recent_users(limit=100000)

    async def is_user_banned(self, user_id: int) -> bool:
        if self._use_pg and self._pool:
            async with self._pool.acquire() as conn:
                val = await conn.fetchval(
                    "SELECT is_banned FROM users WHERE user_id = $1;", user_id
                )
                return bool(val)
        assert self._sqlite is not None
        row = self._sqlite.execute(
            "SELECT is_banned FROM users WHERE user_id = ?", (user_id,)
        ).fetchone()
        return bool(row and row[0])

    async def set_user_banned(self, user_id: int, banned: bool) -> None:
        if self._use_pg and self._pool:
            async with self._pool.acquire() as conn:
                await conn.execute(
                    "UPDATE users SET is_banned = $1 WHERE user_id = $2;",
                    banned,
                    user_id,
                )
            return
        assert self._sqlite is not None
        self._sqlite.execute(
            "UPDATE users SET is_banned = ? WHERE user_id = ?",
            (1 if banned else 0, user_id),
        )
        self._sqlite.commit()
