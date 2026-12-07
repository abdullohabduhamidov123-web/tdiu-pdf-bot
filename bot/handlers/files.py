from __future__ import annotations

import html
import logging
import re
import tempfile
from pathlib import Path

from aiogram import Bot, F, Router
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.types import CallbackQuery, FSInputFile, Message

from bot.batch import BatchManager, CompletedBatch, FileItem
from bot.config import Config
from bot.converters.documents import (
    add_watermark_pdf,
    compress_pdf,
    lock_pdf,
    merge_pdfs,
    number_pdf_pages,
    office_to_pdf,
    pdf_to_docx,
    pdf_to_images,
    rotate_pdf,
    split_pdf,
    unlock_pdf,
    url_to_pdf,
)
from bot.converters.images import compress_image, convert_image, images_to_pdf, scan_image
from bot.converters.media import (
    compress_audio,
    compress_video,
    extract_mp3,
    transcribe_audio_groq,
)
from bot.db import Database
from bot.keyboards import (
    batch_actions_keyboard,
    result_actions_keyboard,
    rotate_angle_keyboard,
)
from bot.locales import t
from bot.results import ResultStore
from bot.security import RateLimiter

logger = logging.getLogger(__name__)
router = Router(name="files")

OFFICE_EXTS = {".docx", ".doc", ".pptx", ".ppt", ".xlsx", ".xls", ".odt", ".ods", ".odp", ".rtf", ".html", ".htm"}
IMAGE_EXTS = {".jpg", ".jpeg", ".png", ".webp", ".heic", ".heif", ".bmp", ".tiff"}
AUDIO_EXTS = {".mp3", ".ogg", ".oga", ".wav", ".m4a", ".flac", ".aac", ".opus", ".wma"}
VIDEO_EXTS = {".mp4", ".mov", ".mkv", ".avi", ".webm", ".m4v", ".3gp"}

# Guided menu operation -> (expected_category, prompt_locale_key, actual_action)
GUIDED_OPS: dict[str, tuple[str, str, str]] = {
    "pdfmerge": ("pdf", "prompt_send_pdfs", "pdfmerge"),
    "pdfsplit": ("pdf", "prompt_send_pdf", "pdfsplit"),
    "pdfcmp": ("pdf", "prompt_send_pdf", "pdfcmp"),
    "pdfrot": ("pdf", "prompt_send_pdf", "pdfrot"),
    "pdfnum": ("pdf", "prompt_send_pdf", "pdfnum"),
    "pdfwm": ("pdf", "prompt_send_pdf", "pdfwm"),
    "pdflock": ("pdf", "prompt_send_pdf", "pdflock"),
    "pdfunlock": ("pdf", "prompt_send_pdf", "pdfunlock"),
    "pdf2docx": ("pdf", "prompt_send_pdf", "pdf2docx"),
    "pdf2img": ("pdf", "prompt_send_pdf", "pdf2img"),
    "img2pdf": ("image", "prompt_send_images", "img2pdf"),
    "imgscan": ("image", "prompt_send_images", "imgscan"),
    "img2jpg": ("image", "prompt_send_images", "img2jpg"),
    "img2png": ("image", "prompt_send_images", "img2png"),
    "img2webp": ("image", "prompt_send_images", "img2webp"),
    "imgcmp": ("image", "prompt_send_images", "imgcmp"),
    "word2pdf": ("office", "prompt_send_word", "off2pdf"),
    "excel2pdf": ("office", "prompt_send_excel", "off2pdf"),
    "ppt2pdf": ("office", "prompt_send_ppt", "off2pdf"),
    "stt": ("audio_or_video", "prompt_send_audio", "stt"),
    "to_mp3": ("audio_or_video", "prompt_send_video", "to_mp3"),
    "audcmp": ("audio", "prompt_send_audio", "audcmp"),
    "vidcmp": ("video", "prompt_send_video", "vidcmp"),
}


class BotStates(StatesGroup):
    waiting_guided_files = State()
    waiting_url = State()
    waiting_split_pages = State()
    waiting_lock_password = State()
    waiting_unlock_password = State()
    waiting_watermark_text = State()
    waiting_rename_file = State()
    waiting_edit_caption = State()


def _sanitize_filename(name: str, default: str = "file") -> str:
    cleaned = re.sub(r'[\\/:*?"<>|\r\n]+', "_", name).strip().strip(".")
    return cleaned[:80] or default


def _detect_file_item(message: Message) -> tuple[FileItem | None, int]:
    """Return (FileItem or None, file_size_bytes)."""
    if message.photo:
        photo = message.photo[-1]
        return (
            FileItem(
                message_id=message.message_id,
                file_id=photo.file_id,
                file_name=f"photo_{message.message_id}.jpg",
                ext=".jpg",
                category="image",
            ),
            photo.file_size or 0,
        )

    if message.voice:
        return (
            FileItem(
                message_id=message.message_id,
                file_id=message.voice.file_id,
                file_name=f"voice_{message.message_id}.ogg",
                ext=".ogg",
                category="audio",
            ),
            message.voice.file_size or 0,
        )

    if message.audio:
        name = message.audio.file_name or f"audio_{message.message_id}.mp3"
        ext = Path(name).suffix.lower() or ".mp3"
        return (
            FileItem(
                message_id=message.message_id,
                file_id=message.audio.file_id,
                file_name=name,
                ext=ext,
                category="audio",
            ),
            message.audio.file_size or 0,
        )

    if message.video:
        name = message.video.file_name or f"video_{message.message_id}.mp4"
        ext = Path(name).suffix.lower() or ".mp4"
        return (
            FileItem(
                message_id=message.message_id,
                file_id=message.video.file_id,
                file_name=name,
                ext=ext,
                category="video",
            ),
            message.video.file_size or 0,
        )

    if message.video_note:
        return (
            FileItem(
                message_id=message.message_id,
                file_id=message.video_note.file_id,
                file_name=f"videonote_{message.message_id}.mp4",
                ext=".mp4",
                category="video",
            ),
            message.video_note.file_size or 0,
        )

    if message.document:
        doc = message.document
        name = doc.file_name or f"file_{message.message_id}"
        ext = Path(name).suffix.lower()
        size = doc.file_size or 0

        if ext == ".pdf":
            cat = "pdf"
        elif ext in OFFICE_EXTS:
            cat = "office"
        elif ext in IMAGE_EXTS:
            cat = "image"
        elif ext in AUDIO_EXTS:
            cat = "audio"
        elif ext in VIDEO_EXTS:
            cat = "video"
        else:
            return None, size

        return (
            FileItem(
                message_id=message.message_id,
                file_id=doc.file_id,
                file_name=name,
                ext=ext,
                category=cat,
            ),
            size,
        )

    return None, 0


async def _download_item(bot: Bot, item: FileItem, target_dir: Path, idx: int) -> Path:
    tg_file = await bot.get_file(item.file_id)
    safe_stem = _sanitize_filename(Path(item.file_name).stem, f"file_{idx}")[:40]
    local_path = target_dir / f"{idx:03d}_{safe_stem}{item.ext}"
    await bot.download_file(tg_file.file_path, destination=local_path)
    return local_path


async def _send_result_file(
    bot: Bot,
    results: ResultStore,
    chat_id: int,
    user_id: int,
    file_path: Path,
    lang: str,
    bot_username: str,
    media_type: str = "document",
    custom_caption: str | None = None,
) -> None:
    caption = (
        t(lang, "custom_caption_footer", caption=html.escape(custom_caption), bot_username=bot_username)
        if custom_caption
        else t(lang, "done_footer", bot_username=bot_username)
    )
    input_file = FSInputFile(file_path, filename=file_path.name)

    if media_type == "audio":
        sent = await bot.send_audio(chat_id, input_file, caption=caption)
        file_id = sent.audio.file_id if sent.audio else ""
    elif media_type == "video":
        sent = await bot.send_video(chat_id, input_file, caption=caption)
        file_id = sent.video.file_id if sent.video else ""
    else:
        sent = await bot.send_document(chat_id, input_file, caption=caption)
        file_id = sent.document.file_id if sent.document else ""

    if file_id:
        res_id = results.save(
            user_id=user_id,
            chat_id=chat_id,
            message_id=sent.message_id,
            file_id=file_id,
            file_name=file_path.name,
            media_type=media_type,
        )
        try:
            await bot.edit_message_reply_markup(
                chat_id=chat_id,
                message_id=sent.message_id,
                reply_markup=result_actions_keyboard(res_id, lang),
            )
        except Exception:
            pass


async def _send_long_text(bot: Bot, chat_id: int, header: str, body: str, footer: str = "") -> None:
    full = header + html.escape(body) + (f"\n\n{footer}" if footer else "")
    limit = 4000
    for i in range(0, len(full), limit):
        await bot.send_message(chat_id=chat_id, text=full[i : i + limit])


async def _execute_batch_action(
    action: str,
    batch: CompletedBatch,
    bot: Bot,
    db: Database,
    config: Config,
    results: ResultStore,
    limiter: RateLimiter,
    bot_username: str,
    state: FSMContext,
    lang: str,
) -> None:
    # Interactive actions that need one more input from the user
    if action == "pdfsplit":
        await state.set_state(BotStates.waiting_split_pages)
        await state.update_data(batch_id=batch.batch_id)
        await bot.send_message(batch.chat_id, t(lang, "ask_split_pages"))
        return

    if action == "pdflock":
        await state.set_state(BotStates.waiting_lock_password)
        await state.update_data(batch_id=batch.batch_id)
        await bot.send_message(batch.chat_id, t(lang, "ask_lock_password"))
        return

    if action == "pdfunlock":
        await state.set_state(BotStates.waiting_unlock_password)
        await state.update_data(batch_id=batch.batch_id)
        await bot.send_message(batch.chat_id, t(lang, "ask_unlock_password"))
        return

    if action == "pdfwm":
        await state.set_state(BotStates.waiting_watermark_text)
        await state.update_data(batch_id=batch.batch_id)
        await bot.send_message(batch.chat_id, t(lang, "ask_watermark_text"))
        return

    if action == "pdfrot":
        await bot.send_message(
            batch.chat_id,
            t(lang, "ask_rotate_angle"),
            reply_markup=rotate_angle_keyboard(batch.batch_id, lang),
        )
        return

    if action == "pdfmerge" and len(batch.items) < 2:
        await bot.send_message(batch.chat_id, t(lang, "need_two_pdfs"))
        return

    limit_err = limiter.check_and_acquire(batch.user_id, action)
    if limit_err:
        await bot.send_message(batch.chat_id, t(lang, limit_err))
        return

    status_msg = await bot.send_message(chat_id=batch.chat_id, text=t(lang, "processing"))

    try:
        with tempfile.TemporaryDirectory(prefix="tgconv_") as tmp:
            tmp_dir = Path(tmp)
            in_dir = tmp_dir / "in"
            out_dir = tmp_dir / "out"
            in_dir.mkdir()
            out_dir.mkdir()

            downloaded: list[Path] = []
            for idx, item in enumerate(batch.items, start=1):
                downloaded.append(await _download_item(bot, item, in_dir, idx))

            if action == "img2pdf":
                out_file = out_dir / "TDIU_images.pdf"
                await images_to_pdf(downloaded, out_file)
                await _send_result_file(bot, results, batch.chat_id, batch.user_id, out_file, lang, bot_username)

            elif action == "imgscan":
                for idx, p in enumerate(downloaded, start=1):
                    out_file = out_dir / f"scanned_{idx}.jpg"
                    await scan_image(p, out_file)
                    await _send_result_file(bot, results, batch.chat_id, batch.user_id, out_file, lang, bot_username)

            elif action in ("img2jpg", "img2png", "img2webp"):
                fmt = action.replace("img2", "")
                for idx, p in enumerate(downloaded, start=1):
                    out_file = out_dir / f"image_{idx}.{fmt}"
                    await convert_image(p, out_file, fmt)
                    await _send_result_file(bot, results, batch.chat_id, batch.user_id, out_file, lang, bot_username)

            elif action == "imgcmp":
                for idx, p in enumerate(downloaded, start=1):
                    out_file = out_dir / f"compressed_{idx}.jpg"
                    await compress_image(p, out_file)
                    await _send_result_file(bot, results, batch.chat_id, batch.user_id, out_file, lang, bot_username)

            elif action == "off2pdf":
                for p in downloaded:
                    out_file = await office_to_pdf(p, out_dir)
                    await _send_result_file(bot, results, batch.chat_id, batch.user_id, out_file, lang, bot_username)

            elif action == "pdf2docx":
                for p in downloaded:
                    out_file = out_dir / f"{p.stem}.docx"
                    await pdf_to_docx(p, out_file)
                    await _send_result_file(bot, results, batch.chat_id, batch.user_id, out_file, lang, bot_username)

            elif action == "pdf2img":
                imgs = await pdf_to_images(downloaded[0], out_dir, max_pages=20)
                for img_path in imgs:
                    await _send_result_file(bot, results, batch.chat_id, batch.user_id, img_path, lang, bot_username)
                if len(imgs) == 20:
                    await bot.send_message(batch.chat_id, t(lang, "pdf_to_img_note", count=20))

            elif action == "pdfmerge":
                out_file = out_dir / "merged.pdf"
                await merge_pdfs(downloaded, out_file)
                await _send_result_file(bot, results, batch.chat_id, batch.user_id, out_file, lang, bot_username)

            elif action == "pdfcmp":
                for p in downloaded:
                    out_file = out_dir / f"compressed_{p.name}"
                    await compress_pdf(p, out_file)
                    await _send_result_file(bot, results, batch.chat_id, batch.user_id, out_file, lang, bot_username)

            elif action == "pdfnum":
                for p in downloaded:
                    out_file = out_dir / f"numbered_{p.name}"
                    await number_pdf_pages(p, out_file)
                    await _send_result_file(bot, results, batch.chat_id, batch.user_id, out_file, lang, bot_username)

            elif action == "to_mp3":
                for p in downloaded:
                    out_file = out_dir / f"{p.stem}.mp3"
                    await extract_mp3(p, out_file)
                    await _send_result_file(
                        bot, results, batch.chat_id, batch.user_id, out_file, lang, bot_username, media_type="audio"
                    )

            elif action == "audcmp":
                for p in downloaded:
                    out_file = out_dir / f"compressed_{p.stem}.mp3"
                    await compress_audio(p, out_file)
                    await _send_result_file(
                        bot, results, batch.chat_id, batch.user_id, out_file, lang, bot_username, media_type="audio"
                    )

            elif action == "vidcmp":
                for p in downloaded:
                    out_file = out_dir / f"compressed_{p.stem}.mp4"
                    await compress_video(p, out_file)
                    await _send_result_file(
                        bot, results, batch.chat_id, batch.user_id, out_file, lang, bot_username, media_type="video"
                    )

            elif action == "stt":
                if not config.groq_api_key:
                    await status_msg.edit_text(t(lang, "groq_missing"))
                    return
                for p in downloaded:
                    text_out = await transcribe_audio_groq(p, config.groq_api_key, tmp_dir)
                    if not text_out:
                        await bot.send_message(batch.chat_id, t(lang, "transcript_empty"))
                    else:
                        await _send_long_text(
                            bot,
                            batch.chat_id,
                            t(lang, "transcript_header"),
                            text_out,
                            footer=t(lang, "done_footer", bot_username=bot_username),
                        )

            await db.log_conversion(batch.user_id, action, file_count=len(batch.items))
            await status_msg.delete()

    except Exception as exc:
        logger.exception("Conversion error (%s)", action)
        await status_msg.edit_text(t(lang, "error", err=html.escape(str(exc)[:300])))
    finally:
        limiter.release(batch.user_id)


# --- Menu-guided operation selection ---

@router.callback_query(F.data.startswith("op:"))
async def cb_menu_operation(
    callback: CallbackQuery, db: Database, state: FSMContext
) -> None:
    op = callback.data.split(":", 1)[1]
    lang = await db.get_language(callback.from_user.id)
    await callback.answer()

    if op == "url2pdf":
        await state.set_state(BotStates.waiting_url)
        if callback.message:
            await callback.message.answer(t(lang, "prompt_send_url"))
        return

    if op not in GUIDED_OPS:
        return

    _, prompt_key, _ = GUIDED_OPS[op]
    await state.set_state(BotStates.waiting_guided_files)
    await state.update_data(guided_op=op)
    if callback.message:
        await callback.message.answer(t(lang, prompt_key))


# --- Incoming media (works in BOTH Guided Menu mode and Auto-detect mode) ---

@router.message(F.photo | F.document | F.audio | F.voice | F.video | F.video_note)
async def handle_incoming_media(
    message: Message,
    bot: Bot,
    db: Database,
    config: Config,
    batches: BatchManager,
    results: ResultStore,
    limiter: RateLimiter,
    bot_username: str,
    state: FSMContext,
) -> None:
    user = message.from_user
    if not user:
        return

    lang = await db.upsert_user(user.id, user.username, user.full_name)
    item, file_size = _detect_file_item(message)

    if file_size > config.max_file_size_bytes:
        await message.reply(t(lang, "file_too_large", max_mb=config.max_file_size_mb))
        return

    if item is None:
        await message.reply(t(lang, "unsupported"))
        return

    async def on_ready(batch: CompletedBatch) -> None:
        cur_state = await state.get_state()
        if cur_state == BotStates.waiting_guided_files.state:
            data = await state.get_data()
            op = data.get("guided_op", "")
            if op in GUIDED_OPS:
                expected_cat, _, actual_action = GUIDED_OPS[op]
                cat_ok = (
                    (expected_cat == batch.category)
                    or (expected_cat == "audio_or_video" and batch.category in ("audio", "video"))
                )
                if not cat_ok:
                    await bot.send_message(batch.chat_id, t(lang, "wrong_file_type"))
                    return
                await state.clear()
                await _execute_batch_action(
                    actual_action, batch, bot, db, config, results, limiter, bot_username, state, lang
                )
                return

        # Default: Smart Auto-detect mode
        key_map = {
            "image": "batch_ready_images",
            "pdf": "batch_ready_pdfs",
            "office": "batch_ready_office",
            "audio": "batch_ready_audio",
            "video": "batch_ready_video",
        }
        text = t(lang, key_map[batch.category], count=len(batch.items))
        kb = batch_actions_keyboard(batch, lang)
        await bot.send_message(chat_id=batch.chat_id, text=text, reply_markup=kb)

    await batches.add_item(
        user_id=user.id,
        chat_id=message.chat.id,
        item=item,
        on_ready=on_ready,
    )


# --- Auto-detect action buttons ---

@router.callback_query(F.data.startswith("act:"))
async def handle_action_callback(
    callback: CallbackQuery,
    bot: Bot,
    db: Database,
    config: Config,
    batches: BatchManager,
    results: ResultStore,
    limiter: RateLimiter,
    bot_username: str,
    state: FSMContext,
) -> None:
    parts = callback.data.split(":")
    if len(parts) != 3:
        await callback.answer()
        return

    _, action, batch_id = parts
    user_id = callback.from_user.id
    lang = await db.get_language(user_id)
    batch = batches.get_batch(batch_id)

    if not batch or batch.user_id != user_id:
        await callback.answer(t(lang, "batch_expired"), show_alert=True)
        return

    await callback.answer()
    await _execute_batch_action(
        action, batch, bot, db, config, results, limiter, bot_username, state, lang
    )


# --- Rotate angle callback ---

@router.callback_query(F.data.startswith("rot:"))
async def handle_rotate_callback(
    callback: CallbackQuery,
    bot: Bot,
    db: Database,
    batches: BatchManager,
    results: ResultStore,
    bot_username: str,
) -> None:
    parts = callback.data.split(":")
    if len(parts) != 3:
        await callback.answer()
        return

    _, angle_str, batch_id = parts
    user_id = callback.from_user.id
    lang = await db.get_language(user_id)
    batch = batches.get_batch(batch_id)
    if not batch or batch.user_id != user_id:
        await callback.answer(t(lang, "batch_expired"), show_alert=True)
        return

    await callback.answer()
    status_msg = await bot.send_message(batch.chat_id, t(lang, "processing"))
    try:
        angle = int(angle_str)
        with tempfile.TemporaryDirectory(prefix="tgrot_") as tmp:
            tmp_dir = Path(tmp)
            in_pdf = await _download_item(bot, batch.items[0], tmp_dir, 1)
            out_pdf = tmp_dir / f"rotated_{angle}_{in_pdf.name}"
            await rotate_pdf(in_pdf, out_pdf, angle)
            await _send_result_file(bot, results, batch.chat_id, user_id, out_pdf, lang, bot_username)
            await db.log_conversion(user_id, f"pdfrot_{angle}", 1)
        await status_msg.delete()
    except Exception as exc:
        logger.exception("PDF rotate error")
        await status_msg.edit_text(t(lang, "error", err=html.escape(str(exc)[:300])))


# --- Post-result Rename & Custom Caption callbacks ---

@router.callback_query(F.data.startswith("res:"))
async def handle_result_action(
    callback: CallbackQuery,
    db: Database,
    results: ResultStore,
    state: FSMContext,
) -> None:
    parts = callback.data.split(":")
    if len(parts) != 3:
        await callback.answer()
        return

    _, op, res_id = parts
    user_id = callback.from_user.id
    lang = await db.get_language(user_id)
    res = results.get(res_id)
    if not res or res.user_id != user_id:
        await callback.answer(t(lang, "batch_expired"), show_alert=True)
        return

    await callback.answer()
    if op == "rename":
        await state.set_state(BotStates.waiting_rename_file)
        await state.update_data(res_id=res_id)
        if callback.message:
            await callback.message.answer(t(lang, "ask_new_filename"))
    elif op == "caption":
        await state.set_state(BotStates.waiting_edit_caption)
        await state.update_data(res_id=res_id)
        if callback.message:
            await callback.message.answer(t(lang, "ask_new_caption"))


# --- FSM Text Input Handlers ---

@router.message(BotStates.waiting_url, F.text)
async def handle_url_input(
    message: Message,
    bot: Bot,
    db: Database,
    results: ResultStore,
    bot_username: str,
    state: FSMContext,
) -> None:
    user_id = message.from_user.id
    lang = await db.get_language(user_id)
    await state.clear()
    status_msg = await message.answer(t(lang, "processing"))
    try:
        with tempfile.TemporaryDirectory(prefix="tgurl_") as tmp:
            out_dir = Path(tmp)
            out_pdf = await url_to_pdf(message.text.strip(), out_dir)
            await _send_result_file(bot, results, message.chat.id, user_id, out_pdf, lang, bot_username)
            await db.log_conversion(user_id, "url2pdf", 1)
        await status_msg.delete()
    except Exception as exc:
        logger.exception("URL to PDF error")
        await status_msg.edit_text(t(lang, "error", err=html.escape(str(exc)[:300])))


@router.message(BotStates.waiting_split_pages, F.text)
async def handle_pdf_split_input(
    message: Message,
    bot: Bot,
    db: Database,
    batches: BatchManager,
    results: ResultStore,
    bot_username: str,
    state: FSMContext,
) -> None:
    user_id = message.from_user.id
    lang = await db.get_language(user_id)
    data = await state.get_data()
    batch = batches.get_batch(data.get("batch_id", ""))
    if not batch:
        await state.clear()
        await message.answer(t(lang, "batch_expired"))
        return

    status_msg = await message.answer(t(lang, "processing"))
    try:
        with tempfile.TemporaryDirectory(prefix="tgsplit_") as tmp:
            tmp_dir = Path(tmp)
            in_pdf = await _download_item(bot, batch.items[0], tmp_dir, 1)
            out_pdf = tmp_dir / f"split_{in_pdf.name}"
            await split_pdf(in_pdf, out_pdf, message.text.strip())
            await _send_result_file(bot, results, message.chat.id, user_id, out_pdf, lang, bot_username)
            await db.log_conversion(user_id, "pdfsplit", 1)
        await state.clear()
        await status_msg.delete()
    except ValueError:
        await status_msg.edit_text(t(lang, "invalid_pages"))
    except Exception as exc:
        logger.exception("PDF split error")
        await state.clear()
        await status_msg.edit_text(t(lang, "error", err=html.escape(str(exc)[:300])))


@router.message(BotStates.waiting_watermark_text, F.text)
async def handle_pdf_watermark_input(
    message: Message,
    bot: Bot,
    db: Database,
    batches: BatchManager,
    results: ResultStore,
    bot_username: str,
    state: FSMContext,
) -> None:
    user_id = message.from_user.id
    lang = await db.get_language(user_id)
    data = await state.get_data()
    batch = batches.get_batch(data.get("batch_id", ""))
    await state.clear()
    if not batch:
        await message.answer(t(lang, "batch_expired"))
        return

    status_msg = await message.answer(t(lang, "processing"))
    try:
        with tempfile.TemporaryDirectory(prefix="tgwm_") as tmp:
            tmp_dir = Path(tmp)
            in_pdf = await _download_item(bot, batch.items[0], tmp_dir, 1)
            out_pdf = tmp_dir / f"watermarked_{in_pdf.name}"
            await add_watermark_pdf(in_pdf, out_pdf, message.text.strip())
            await _send_result_file(bot, results, message.chat.id, user_id, out_pdf, lang, bot_username)
            await db.log_conversion(user_id, "pdfwm", 1)
        await status_msg.delete()
    except Exception as exc:
        logger.exception("PDF watermark error")
        await status_msg.edit_text(t(lang, "error", err=html.escape(str(exc)[:300])))


@router.message(BotStates.waiting_lock_password, F.text)
async def handle_pdf_lock_input(
    message: Message,
    bot: Bot,
    db: Database,
    batches: BatchManager,
    results: ResultStore,
    bot_username: str,
    state: FSMContext,
) -> None:
    user_id = message.from_user.id
    lang = await db.get_language(user_id)
    data = await state.get_data()
    batch = batches.get_batch(data.get("batch_id", ""))
    await state.clear()
    if not batch:
        await message.answer(t(lang, "batch_expired"))
        return

    password = message.text.strip()
    try:
        await message.delete()
    except Exception:
        pass
    status_msg = await message.answer(t(lang, "processing"))
    try:
        with tempfile.TemporaryDirectory(prefix="tglock_") as tmp:
            tmp_dir = Path(tmp)
            in_pdf = await _download_item(bot, batch.items[0], tmp_dir, 1)
            out_pdf = tmp_dir / f"protected_{in_pdf.name}"
            await lock_pdf(in_pdf, out_pdf, password)
            await _send_result_file(bot, results, message.chat.id, user_id, out_pdf, lang, bot_username)
            await db.log_conversion(user_id, "pdflock", 1)
        await status_msg.delete()
    except Exception as exc:
        logger.exception("PDF lock error")
        await status_msg.edit_text(t(lang, "error", err=html.escape(str(exc)[:300])))


@router.message(BotStates.waiting_unlock_password, F.text)
async def handle_pdf_unlock_input(
    message: Message,
    bot: Bot,
    db: Database,
    batches: BatchManager,
    results: ResultStore,
    bot_username: str,
    state: FSMContext,
) -> None:
    user_id = message.from_user.id
    lang = await db.get_language(user_id)
    data = await state.get_data()
    batch = batches.get_batch(data.get("batch_id", ""))
    await state.clear()
    if not batch:
        await message.answer(t(lang, "batch_expired"))
        return

    password = message.text.strip()
    try:
        await message.delete()
    except Exception:
        pass
    status_msg = await message.answer(t(lang, "processing"))
    try:
        with tempfile.TemporaryDirectory(prefix="tgunlock_") as tmp:
            tmp_dir = Path(tmp)
            in_pdf = await _download_item(bot, batch.items[0], tmp_dir, 1)
            out_pdf = tmp_dir / f"unlocked_{in_pdf.name}"
            await unlock_pdf(in_pdf, out_pdf, password)
            await _send_result_file(bot, results, message.chat.id, user_id, out_pdf, lang, bot_username)
            await db.log_conversion(user_id, "pdfunlock", 1)
        await status_msg.delete()
    except (PermissionError, ValueError):
        await status_msg.edit_text(t(lang, "wrong_password"))
    except Exception as exc:
        logger.exception("PDF unlock error")
        await status_msg.edit_text(t(lang, "error", err=html.escape(str(exc)[:300])))


@router.message(BotStates.waiting_rename_file, F.text)
async def handle_rename_input(
    message: Message,
    bot: Bot,
    db: Database,
    results: ResultStore,
    bot_username: str,
    state: FSMContext,
) -> None:
    user_id = message.from_user.id
    lang = await db.get_language(user_id)
    data = await state.get_data()
    res = results.get(data.get("res_id", ""))
    await state.clear()
    if not res:
        await message.answer(t(lang, "batch_expired"))
        return

    status_msg = await message.answer(t(lang, "processing"))
    try:
        orig_ext = Path(res.file_name).suffix or ".pdf"
        raw_name = message.text.strip()
        # Strip extension if user typed it, then re-attach original extension safely
        if raw_name.lower().endswith(orig_ext.lower()):
            raw_name = raw_name[: -len(orig_ext)]
        new_name = _sanitize_filename(raw_name, "file") + orig_ext

        with tempfile.TemporaryDirectory(prefix="tgrename_") as tmp:
            tg_file = await bot.get_file(res.file_id)
            local_path = Path(tmp) / new_name
            await bot.download_file(tg_file.file_path, destination=local_path)
            await _send_result_file(
                bot,
                results,
                message.chat.id,
                user_id,
                local_path,
                lang,
                bot_username,
                media_type=res.media_type,
            )
        await status_msg.delete()
    except Exception as exc:
        logger.exception("File rename error")
        await status_msg.edit_text(t(lang, "error", err=html.escape(str(exc)[:300])))


@router.message(BotStates.waiting_edit_caption, F.text)
async def handle_caption_input(
    message: Message,
    bot: Bot,
    db: Database,
    results: ResultStore,
    bot_username: str,
    state: FSMContext,
) -> None:
    user_id = message.from_user.id
    lang = await db.get_language(user_id)
    data = await state.get_data()
    res = results.get(data.get("res_id", ""))
    await state.clear()
    if not res:
        await message.answer(t(lang, "batch_expired"))
        return

    user_caption = message.text.strip()[:800]
    new_caption = t(
        lang,
        "custom_caption_footer",
        caption=html.escape(user_caption),
        bot_username=bot_username,
    )
    try:
        await bot.edit_message_caption(
            chat_id=res.chat_id,
            message_id=res.message_id,
            caption=new_caption,
            reply_markup=result_actions_keyboard(res.res_id, lang),
        )
        await message.answer(t(lang, "caption_updated"))
    except Exception as exc:
        logger.exception("Edit caption error")
        await message.answer(t(lang, "error", err=html.escape(str(exc)[:300])))
