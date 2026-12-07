from __future__ import annotations

import asyncio
import csv
import html
import io
from datetime import datetime, timezone

from aiogram import Bot, F, Router
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.types import BufferedInputFile, CallbackQuery, Message

from bot.config import Config
from bot.db import Database
from bot.keyboards import admin_back_keyboard, admin_keyboard
from bot.locales import t

router = Router(name="admin")

ACTION_LABELS: dict[str, str] = {
    "img2pdf": "📸 Rasmlar → PDF",
    "imgscan": "📄 Skaner effekti",
    "img2jpg": "🖼 → JPG",
    "img2png": "🖼 → PNG",
    "img2webp": "🖼 → WEBP",
    "imgcmp": "🗜 Rasm siqish",
    "off2pdf": "📄 Word/PPTX/Excel → PDF",
    "pdf2docx": "📝 PDF → Word",
    "pdf2img": "🖼 PDF → Rasmlar",
    "pdfmerge": "➕ PDF birlashtirish",
    "pdfsplit": "✂️ PDF sahifa ajratish",
    "pdfcmp": "🗜 PDF siqish",
    "pdfnum": "🔢 Sahifa raqamlash",
    "pdfwm": "💧 Watermark",
    "pdflock": "🔒 PDF parollash",
    "pdfunlock": "🔓 PDF parol ochish",
    "pdfrot_90": "🔄 PDF aylantirish (90°)",
    "pdfrot_180": "🔄 PDF aylantirish (180°)",
    "pdfrot_270": "🔄 PDF aylantirish (270°)",
    "url2pdf": "🌐 URL → PDF",
    "stt": "🎙 Ovoz → Matn",
    "to_mp3": "🎵 MP3 ajratish",
    "audcmp": "🗜 Audio siqish",
    "vidcmp": "🗜 Video siqish",
}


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


@router.callback_query(F.data == "adm:users")
async def cb_admin_recent_users(
    callback: CallbackQuery, db: Database, config: Config
) -> None:
    lang = await db.get_language(callback.from_user.id)
    if not _is_admin(callback.from_user.id, config):
        await callback.answer(t(lang, "admin_only"), show_alert=True)
        return

    users = await db.get_recent_users(limit=20)
    lines = [t(lang, "recent_users_title")]
    if not users:
        lines.append(t(lang, "no_data"))
    else:
        for idx, u in enumerate(users, start=1):
            name = html.escape(u["full_name"] or "Nomsiz")
            uname = f"@{html.escape(u['username'])}" if u["username"] else "—"
            lines.append(
                f"{idx}. <b>{name}</b> ({uname}) | <code>{u['user_id']}</code>\n"
                f"   🌐 {u['language']} · 🔄 {u['conv_count']} · 🕒 {u['last_active']}"
            )

    text = "\n".join(lines)[:4000]
    await callback.answer()
    if callback.message:
        await callback.message.edit_text(text, reply_markup=admin_back_keyboard(lang))


@router.callback_query(F.data == "adm:top")
async def cb_admin_top_actions(
    callback: CallbackQuery, db: Database, config: Config
) -> None:
    lang = await db.get_language(callback.from_user.id)
    if not _is_admin(callback.from_user.id, config):
        await callback.answer(t(lang, "admin_only"), show_alert=True)
        return

    top = await db.get_top_actions(limit=15)
    lines = [t(lang, "top_actions_title")]
    if not top:
        lines.append(t(lang, "no_data"))
    else:
        for idx, (action, count) in enumerate(top, start=1):
            label = ACTION_LABELS.get(action, action)
            lines.append(f"{idx}. {label} — <b>{count}</b>")

    await callback.answer()
    if callback.message:
        await callback.message.edit_text(
            "\n".join(lines), reply_markup=admin_back_keyboard(lang)
        )


@router.callback_query(F.data == "adm:export")
async def cb_admin_export_csv(
    callback: CallbackQuery, db: Database, config: Config
) -> None:
    lang = await db.get_language(callback.from_user.id)
    if not _is_admin(callback.from_user.id, config):
        await callback.answer(t(lang, "admin_only"), show_alert=True)
        return

    await callback.answer()
    users = await db.get_all_users_for_export()

    buf = io.StringIO()
    writer = csv.writer(buf)
    writer.writerow(
        ["user_id", "username", "full_name", "language", "conversions", "created_at", "last_active"]
    )
    for u in users:
        writer.writerow(
            [
                u["user_id"],
                f"@{u['username']}" if u["username"] else "",
                u["full_name"],
                u["language"],
                u["conv_count"],
                u["created_at"],
                u["last_active"],
            ]
        )

    # UTF-8 with BOM so Microsoft Excel opens Uzbek/Cyrillic cleanly
    csv_bytes = buf.getvalue().encode("utf-8-sig")
    stamp = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    doc = BufferedInputFile(csv_bytes, filename=f"tdiu_bot_users_{stamp}.csv")

    if callback.message:
        await callback.message.answer_document(
            doc,
            caption=t(lang, "export_csv_caption", count=len(users)),
        )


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


@router.message(Command("ban"))
async def cmd_ban(message: Message, db: Database, config: Config) -> None:
    user_id = message.from_user.id if message.from_user else None
    lang = await db.get_language(user_id) if user_id else "uz"
    if not _is_admin(user_id, config):
        await message.answer(t(lang, "admin_only"))
        return

    parts = (message.text or "").split()
    if len(parts) != 2 or not parts[1].isdigit():
        await message.answer(t(lang, "admin_ban_usage"))
        return

    target_id = int(parts[1])
    if target_id in config.admin_ids:
        await message.answer(t(lang, "admin_only"))
        return

    await db.set_user_banned(target_id, True)
    await message.answer(t(lang, "admin_banned_ok", uid=target_id))


@router.message(Command("unban"))
async def cmd_unban(message: Message, db: Database, config: Config) -> None:
    user_id = message.from_user.id if message.from_user else None
    lang = await db.get_language(user_id) if user_id else "uz"
    if not _is_admin(user_id, config):
        await message.answer(t(lang, "admin_only"))
        return

    parts = (message.text or "").split()
    if len(parts) != 2 or not parts[1].isdigit():
        await message.answer(t(lang, "admin_ban_usage"))
        return

    target_id = int(parts[1])
    await db.set_user_banned(target_id, False)
    await message.answer(t(lang, "admin_unbanned_ok", uid=target_id))
