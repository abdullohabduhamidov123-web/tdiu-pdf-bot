from __future__ import annotations

import asyncio

from aiogram import Bot, F, Router
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.types import CallbackQuery, Message

from bot.config import Config
from bot.db import Database
from bot.keyboards import admin_keyboard
from bot.locales import t

router = Router(name="admin")


class AdminStates(StatesGroup):
    waiting_broadcast = State()


def _is_admin(user_id: int | None, config: Config) -> bool:
    return bool(user_id and user_id in config.admin_ids)


async def _render_admin_text(db: Database, lang: str) -> str:
    stats = await db.get_stats()
    return t(
        lang,
        "admin_panel",
        total_users=stats.total_users,
        today_users=stats.today_users,
        total_conv=stats.total_conversions,
        today_conv=stats.today_conversions,
    )


@router.message(Command("admin"))
async def cmd_admin(message: Message, db: Database, config: Config) -> None:
    user_id = message.from_user.id if message.from_user else None
    lang = await db.get_language(user_id) if user_id else "uz"
    if not _is_admin(user_id, config):
        await message.answer(t(lang, "admin_only"))
        return
    text = await _render_admin_text(db, lang)
    await message.answer(text, reply_markup=admin_keyboard(lang))


@router.callback_query(F.data == "adm:refresh")
async def cb_admin_refresh(callback: CallbackQuery, db: Database, config: Config) -> None:
    lang = await db.get_language(callback.from_user.id)
    if not _is_admin(callback.from_user.id, config):
        await callback.answer(t(lang, "admin_only"), show_alert=True)
        return
    text = await _render_admin_text(db, lang)
    if callback.message:
        try:
            await callback.message.edit_text(text, reply_markup=admin_keyboard(lang))
        except Exception:
            pass
    await callback.answer()


@router.callback_query(F.data == "adm:broadcast")
async def cb_admin_broadcast(
    callback: CallbackQuery, db: Database, config: Config, state: FSMContext
) -> None:
    lang = await db.get_language(callback.from_user.id)
    if not _is_admin(callback.from_user.id, config):
        await callback.answer(t(lang, "admin_only"), show_alert=True)
        return
    await state.set_state(AdminStates.waiting_broadcast)
    await callback.answer()
    if callback.message:
        await callback.message.answer(t(lang, "ask_broadcast"))


@router.message(AdminStates.waiting_broadcast)
async def handle_broadcast_message(
    message: Message, bot: Bot, db: Database, config: Config, state: FSMContext
) -> None:
    user_id = message.from_user.id if message.from_user else None
    lang = await db.get_language(user_id) if user_id else "uz"
    if not _is_admin(user_id, config):
        await state.clear()
        return

    await state.clear()
    user_ids = await db.get_all_user_ids()
    status = await message.answer(t(lang, "broadcast_started", count=len(user_ids)))

    ok = 0
    fail = 0
    for uid in user_ids:
        try:
            await bot.copy_message(
                chat_id=uid,
                from_chat_id=message.chat.id,
                message_id=message.message_id,
            )
            ok += 1
        except Exception:
            fail += 1
        await asyncio.sleep(0.05)

    await status.edit_text(t(lang, "broadcast_done", ok=ok, fail=fail))
