from __future__ import annotations

from aiogram import F, Router
from aiogram.filters import Command, CommandStart
from aiogram.fsm.context import FSMContext
from aiogram.types import CallbackQuery, Message

from bot.config import Config
from bot.db import Database
from bot.keyboards import (
    back_to_main_keyboard,
    document_menu_keyboard,
    image_menu_keyboard,
    language_keyboard,
    main_menu_keyboard,
    media_menu_keyboard,
    pdf_menu_keyboard,
)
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


@router.message(Command("menu"))
async def cmd_menu(message: Message, db: Database, config: Config, state: FSMContext) -> None:
    await state.clear()
    lang = await db.get_language(message.from_user.id) if message.from_user else "uz"
    await message.answer(
        t(lang, "main_menu_title", max_mb=config.max_file_size_mb),
        reply_markup=main_menu_keyboard(lang),
    )


@router.message(Command("lang"))
async def cmd_lang(message: Message, state: FSMContext) -> None:
    await state.clear()
    await message.answer(
        t("uz", "choose_lang"),
        reply_markup=language_keyboard(),
    )


@router.message(Command("help"))
async def cmd_help(message: Message, db: Database) -> None:
    lang = await db.get_language(message.from_user.id) if message.from_user else "uz"
    await message.answer(t(lang, "help"), reply_markup=back_to_main_keyboard(lang))


@router.message(Command("cancel"))
async def cmd_cancel(message: Message, db: Database, config: Config, state: FSMContext) -> None:
    await state.clear()
    lang = await db.get_language(message.from_user.id) if message.from_user else "uz"
    await message.answer(
        f"{t(lang, 'cancelled')}\n\n{t(lang, 'main_menu_title', max_mb=config.max_file_size_mb)}",
        reply_markup=main_menu_keyboard(lang),
    )


@router.callback_query(F.data.startswith("lang:"))
async def cb_set_lang(
    callback: CallbackQuery, db: Database, config: Config, state: FSMContext
) -> None:
    await state.clear()
    lang = callback.data.split(":", 1)[1]
    if lang not in ("uz", "ru", "en"):
        lang = "uz"
    user = callback.from_user
    await db.upsert_user(user.id, user.username, user.full_name, language=lang)
    await callback.answer()
    if callback.message:
        await callback.message.edit_text(
            f"{t(lang, 'lang_saved')}\n\n{t(lang, 'main_menu_title', max_mb=config.max_file_size_mb)}",
            reply_markup=main_menu_keyboard(lang),
        )


@router.callback_query(F.data.startswith("menu:"))
async def cb_menu_navigation(
    callback: CallbackQuery, db: Database, config: Config, state: FSMContext
) -> None:
    await state.clear()
    section = callback.data.split(":", 1)[1]
    lang = await db.get_language(callback.from_user.id)
    await callback.answer()

    if not callback.message:
        return

    if section == "main_new":
        await callback.message.answer(
            t(lang, "main_menu_title", max_mb=config.max_file_size_mb),
            reply_markup=main_menu_keyboard(lang),
        )
        return

    if section == "main":
        await callback.message.edit_text(
            t(lang, "main_menu_title", max_mb=config.max_file_size_mb),
            reply_markup=main_menu_keyboard(lang),
        )
    elif section == "pdf":
        await callback.message.edit_text(
            t(lang, "menu_pdf_title"),
            reply_markup=pdf_menu_keyboard(lang),
        )
    elif section == "img":
        await callback.message.edit_text(
            t(lang, "menu_img_title"),
            reply_markup=image_menu_keyboard(lang),
        )
    elif section == "doc":
        await callback.message.edit_text(
            t(lang, "menu_doc_title"),
            reply_markup=document_menu_keyboard(lang),
        )
    elif section == "media":
        await callback.message.edit_text(
            t(lang, "menu_media_title"),
            reply_markup=media_menu_keyboard(lang),
        )
    elif section == "help":
        await callback.message.edit_text(
            t(lang, "help"),
            reply_markup=back_to_main_keyboard(lang),
        )
    elif section == "lang":
        await callback.message.edit_text(
            t(lang, "choose_lang"),
            reply_markup=language_keyboard(),
        )
