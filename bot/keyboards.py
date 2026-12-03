from __future__ import annotations

from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup

from bot.batch import CompletedBatch
from bot.locales import t


def language_keyboard() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(text="🇺🇿 O'zbekcha", callback_data="lang:uz"),
                InlineKeyboardButton(text="🇷🇺 Русский", callback_data="lang:ru"),
                InlineKeyboardButton(text="🇬🇧 English", callback_data="lang:en"),
            ]
        ]
    )


def admin_keyboard(lang: str) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(
                    text=t(lang, "btn_broadcast"), callback_data="adm:broadcast"
                )
            ],
            [
                InlineKeyboardButton(
                    text=t(lang, "btn_refresh"), callback_data="adm:refresh"
                )
            ],
        ]
    )


def batch_actions_keyboard(batch: CompletedBatch, lang: str) -> InlineKeyboardMarkup:
    bid = batch.batch_id
    count = len(batch.items)
    rows: list[list[InlineKeyboardButton]] = []

    if batch.category == "image":
        rows.append(
            [InlineKeyboardButton(text=t(lang, "btn_img_to_pdf"), callback_data=f"act:img2pdf:{bid}")]
        )
        rows.append(
            [
                InlineKeyboardButton(text=t(lang, "btn_to_jpg"), callback_data=f"act:img2jpg:{bid}"),
                InlineKeyboardButton(text=t(lang, "btn_to_png"), callback_data=f"act:img2png:{bid}"),
            ]
        )
        rows.append(
            [
                InlineKeyboardButton(text=t(lang, "btn_to_webp"), callback_data=f"act:img2webp:{bid}"),
                InlineKeyboardButton(text=t(lang, "btn_img_compress"), callback_data=f"act:imgcmp:{bid}"),
            ]
        )

    elif batch.category == "pdf":
        if count >= 2:
            rows.append(
                [InlineKeyboardButton(text=t(lang, "btn_pdf_merge"), callback_data=f"act:pdfmerge:{bid}")]
            )
            rows.append(
                [
                    InlineKeyboardButton(text=t(lang, "btn_pdf_compress"), callback_data=f"act:pdfcmp:{bid}"),
                    InlineKeyboardButton(text=t(lang, "btn_pdf_to_docx"), callback_data=f"act:pdf2docx:{bid}"),
                ]
            )
        else:
            rows.append(
                [InlineKeyboardButton(text=t(lang, "btn_pdf_to_docx"), callback_data=f"act:pdf2docx:{bid}")]
            )
            rows.append(
                [
                    InlineKeyboardButton(text=t(lang, "btn_pdf_split"), callback_data=f"act:pdfsplit:{bid}"),
                    InlineKeyboardButton(text=t(lang, "btn_pdf_compress"), callback_data=f"act:pdfcmp:{bid}"),
                ]
            )
            rows.append(
                [
                    InlineKeyboardButton(text=t(lang, "btn_pdf_lock"), callback_data=f"act:pdflock:{bid}"),
                    InlineKeyboardButton(text=t(lang, "btn_pdf_unlock"), callback_data=f"act:pdfunlock:{bid}"),
                ]
            )

    elif batch.category == "office":
        rows.append(
            [InlineKeyboardButton(text=t(lang, "btn_to_pdf"), callback_data=f"act:off2pdf:{bid}")]
        )

    elif batch.category == "audio":
        rows.append(
            [InlineKeyboardButton(text=t(lang, "btn_voice_to_text"), callback_data=f"act:stt:{bid}")]
        )
        rows.append(
            [
                InlineKeyboardButton(text=t(lang, "btn_to_mp3"), callback_data=f"act:to_mp3:{bid}"),
                InlineKeyboardButton(text=t(lang, "btn_audio_compress"), callback_data=f"act:audcmp:{bid}"),
            ]
        )

    elif batch.category == "video":
        rows.append(
            [
                InlineKeyboardButton(text=t(lang, "btn_video_to_mp3"), callback_data=f"act:to_mp3:{bid}"),
                InlineKeyboardButton(text=t(lang, "btn_video_compress"), callback_data=f"act:vidcmp:{bid}"),
            ]
        )
        rows.append(
            [InlineKeyboardButton(text=t(lang, "btn_voice_to_text"), callback_data=f"act:stt:{bid}")]
        )

    return InlineKeyboardMarkup(inline_keyboard=rows)
