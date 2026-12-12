from __future__ import annotations

import asyncio
import logging

from aiogram import Bot, Dispatcher
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode
from aiogram.fsm.storage.memory import MemoryStorage
from aiogram.types import BotCommand, ErrorEvent

from bot.batch import BatchManager
from bot.config import load_config
from bot.db import Database
from bot.handlers import admin, files, start
from bot.health import start_health_server
from bot.locales import BOT_BIOS, BOT_DESCRIPTIONS
from bot.results import ResultStore
from bot.security import BanMiddleware, RateLimiter

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)-7s | %(name)s | %(message)s",
)
logger = logging.getLogger(__name__)


async def _configure_bot_profile(bot: Bot) -> str:
    """
    Automatically configures the official TDIU 'What can this bot do?' (Description),
    Bio (Short Description), and Telegram Menu Commands on startup.
    Returns the bot's username (without @).
    """
    me = await bot.get_me()
    bot_username = me.username or "tdiu_pdf_bot"

    try:
        # Always show Uzbek TDIU official Description & Bio regardless of Telegram app language
        await bot.set_my_description(description=BOT_DESCRIPTIONS["uz"])
        await bot.set_my_short_description(short_description=BOT_BIOS["uz"])

        for lang_code in ("uz", "ru", "en"):
            await bot.set_my_description(
                description=BOT_DESCRIPTIONS["uz"], language_code=lang_code
            )
            await bot.set_my_short_description(
                short_description=BOT_BIOS["uz"], language_code=lang_code
            )

        await bot.set_my_commands(
            [
                BotCommand(command="start", description="Botni boshlash / Til tanlash"),
                BotCommand(command="menu", description="Asosiy menyu"),
                BotCommand(command="lang", description="Tilni o'zgartirish"),
                BotCommand(command="help", description="Yordam"),
                BotCommand(command="cancel", description="Amalni bekor qilish"),
            ]
        )
        logger.info("Bot profili (TDIU Description, Bio, Commands) muvaffaqiyatli sozlandi (@%s).", bot_username)
    except Exception as exc:
        logger.warning("Bot profilini sozlashda ogohlantirish: %s", exc)

    return bot_username


async def main() -> None:
    config = load_config()
    # Start healthcheck HTTP server FIRST so Render & UptimeRobot never see 502 during boot
    health_runner = await start_health_server(config.port)

    db = Database(config.database_url)
    bot = Bot(
        token=config.bot_token,
        default=DefaultBotProperties(parse_mode=ParseMode.HTML),
    )

    try:
        await db.init()

        batches = BatchManager(wait_seconds=config.batch_wait_seconds)
        results = ResultStore()
        limiter = RateLimiter(admin_ids=config.admin_ids)

        me = await bot.get_me()
        bot_username = me.username or "tdiu_pdf_bot"
        asyncio.create_task(_configure_bot_profile(bot))

        dp = Dispatcher(storage=MemoryStorage())

        @dp.errors()
        async def global_error_handler(event: ErrorEvent) -> bool:
            logger.exception("Unhandled update error: %s", event.exception)
            return True

        # Register global BanMiddleware on both messages and callback queries
        ban_mw = BanMiddleware(db=db, config=config)
        dp.message.middleware(ban_mw)
        dp.callback_query.middleware(ban_mw)

        # Inject shared dependencies into all handlers
        dp["db"] = db
        dp["config"] = config
        dp["batches"] = batches
        dp["results"] = results
        dp["limiter"] = limiter
        dp["bot_username"] = bot_username

        # Register routers (commands & admin before generic media)
        dp.include_router(start.router)
        dp.include_router(admin.router)
        dp.include_router(files.router)

        logger.info("Telegram bot (@%s) ishga tushmoqda...", bot_username)
        await bot.delete_webhook(drop_pending_updates=True)
        await dp.start_polling(bot, allowed_updates=dp.resolve_used_update_types())
    finally:
        await health_runner.cleanup()
        await db.close()
        await bot.session.close()


if __name__ == "__main__":
    asyncio.run(main())
