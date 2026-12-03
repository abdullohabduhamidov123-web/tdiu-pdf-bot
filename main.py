from __future__ import annotations

import asyncio
import logging

from aiogram import Bot, Dispatcher
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode
from aiogram.fsm.storage.memory import MemoryStorage

from bot.batch import BatchManager
from bot.config import load_config
from bot.db import Database
from bot.handlers import admin, files, start
from bot.health import start_health_server

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)-7s | %(name)s | %(message)s",
)
logger = logging.getLogger(__name__)


async def main() -> None:
    config = load_config()
    db = Database(config.database_url)
    await db.init()

    batches = BatchManager(wait_seconds=config.batch_wait_seconds)
    health_runner = await start_health_server(config.port)

    bot = Bot(
        token=config.bot_token,
        default=DefaultBotProperties(parse_mode=ParseMode.HTML),
    )
    dp = Dispatcher(storage=MemoryStorage())

    # Inject shared dependencies into all handlers
    dp["db"] = db
    dp["config"] = config
    dp["batches"] = batches

    # Register routers (order matters: commands & admin before generic media)
    dp.include_router(start.router)
    dp.include_router(admin.router)
    dp.include_router(files.router)

    logger.info("Telegram bot ishga tushmoqda...")
    try:
        await bot.delete_webhook(drop_pending_updates=True)
        await dp.start_polling(bot)
    finally:
        await health_runner.cleanup()
        await db.close()
        await bot.session.close()


if __name__ == "__main__":
    asyncio.run(main())
