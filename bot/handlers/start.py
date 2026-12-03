from __future__ import annotations

from aiogram import F, Router
from aiogram.filters import Command, CommandStart
from aiogram.fsm.context import FSMContext
from aiogram.types import CallbackQuery, Message

from bot.config import Config
from bot.db import Database
from bot.keyboards import language_keyboard
from bot.locales import t

router = Router(name="start")


@router.message(CommandStart())
async def cmd_start(message: Message, db: Database, state: FSMContext) -> None:
    await state.clear()
    user = message.from_user
    if user:
        await db.upsert_user(user.id, user.username, user.full_name)
    await message.answer(
        t("uz", "choose_lang"),
        reply_markup=language_keyboard(),
    )


@router.message(Command("lang"))
async def cmd_lang(message: Message) -> None:
    await message.answer(
        t("uz", "choose_lang"),
        reply_markup=language_keyboard(),
    )


@router.message(Command("help"))
async def cmd_help(message: Message, db: Database) -> None:
    lang = await db.get_language(message.from_user.id) if message.from_user else "uz"
    await message.answer(t(lang, "help"))


@router.message(Command("cancel"))
async def cmd_cancel(message: Message, db: Database, state: FSMContext) -> None:
    await state.clear()
    lang = await db.get_language(message.from_user.id) if message.from_user else "uz"
    await message.answer(t(lang, "cancelled"))


@router.callback_query(F.data.startswith("lang:"))
async def cb_set_lang(callback: CallbackQuery, db: Database, config: Config) -> None:
    lang = callback.data.split(":", 1)[1]
    if lang not in ("uz", "ru", "en"):
        lang = "uz"
    user = callback.from_user
    await db.upsert_user(user.id, user.username, user.full_name, language=lang)
    await callback.answer()
    if callback.message:
        await callback.message.edit_text(
            f"{t(lang, 'lang_saved')}\n\n{t(lang, 'welcome', max_mb=config.max_file_size_mb)}"
        )
