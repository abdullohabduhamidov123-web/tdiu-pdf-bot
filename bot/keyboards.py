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


def main_menu_keyboard(lang: str) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text=t(lang, "m_pdf"), callback_data="menu:pdf")],
            [InlineKeyboardButton(text=t(lang, "m_img"), callback_data="menu:img")],
            [InlineKeyboardButton(text=t(lang, "m_doc"), callback_data="menu:doc")],
            [InlineKeyboardButton(text=t(lang, "m_media"), callback_data="menu:media")],
            [InlineKeyboardButton(text=t(lang, "m_help"), callback_data="menu:help")],
            [InlineKeyboardButton(text=t(lang, "m_lang"), callback_data="menu:lang")],
        ]
    )


def pdf_menu_keyboard(lang: str) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text=t(lang, "btn_pdf_merge"), callback_data="op:pdfmerge")],
            [InlineKeyboardButton(text=t(lang, "btn_pdf_split"), callback_data="op:pdfsplit")],
            [InlineKeyboardButton(text=t(lang, "btn_pdf_compress"), callback_data="op:pdfcmp")],
            [InlineKeyboardButton(text=t(lang, "btn_pdf_rotate"), callback_data="op:pdfrot")],
            [InlineKeyboardButton(text=t(lang, "btn_pdf_number"), callback_data="op:pdfnum")],
            [InlineKeyboardButton(text=t(lang, "btn_pdf_watermark"), callback_data="op:pdfwm")],
            [
                InlineKeyboardButton(text=t(lang, "btn_pdf_lock"), callback_data="op:pdflock"),
                InlineKeyboardButton(text=t(lang, "btn_pdf_unlock"), callback_data="op:pdfunlock"),
            ],
            [InlineKeyboardButton(text=t(lang, "m_back"), callback_data="menu:main")],
        ]
    )


def image_menu_keyboard(lang: str) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text=t(lang, "btn_img_to_pdf"), callback_data="op:img2pdf")],
            [InlineKeyboardButton(text=t(lang, "btn_pdf_to_img"), callback_data="op:pdf2img")],
            [InlineKeyboardButton(text=t(lang, "btn_img_scan"), callback_data="op:imgscan")],
            [
                InlineKeyboardButton(text=t(lang, "btn_to_jpg"), callback_data="op:img2jpg"),
                InlineKeyboardButton(text=t(lang, "btn_to_png"), callback_data="op:img2png"),
            ],
            [
                InlineKeyboardButton(text=t(lang, "btn_to_webp"), callback_data="op:img2webp"),
                InlineKeyboardButton(text=t(lang, "btn_img_compress"), callback_data="op:imgcmp"),
            ],
            [InlineKeyboardButton(text=t(lang, "m_back"), callback_data="menu:main")],
        ]
    )


def document_menu_keyboard(lang: str) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text=t(lang, "btn_pdf_to_docx"), callback_data="op:pdf2docx")],
            [InlineKeyboardButton(text=t(lang, "btn_word_to_pdf"), callback_data="op:word2pdf")],
            [InlineKeyboardButton(text=t(lang, "btn_excel_to_pdf"), callback_data="op:excel2pdf")],
            [InlineKeyboardButton(text=t(lang, "btn_ppt_to_pdf"), callback_data="op:ppt2pdf")],
            [InlineKeyboardButton(text=t(lang, "btn_url_to_pdf"), callback_data="op:url2pdf")],
            [InlineKeyboardButton(text=t(lang, "m_back"), callback_data="menu:main")],
        ]
    )


def media_menu_keyboard(lang: str) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text=t(lang, "btn_voice_to_text"), callback_data="op:stt")],
            [InlineKeyboardButton(text=t(lang, "btn_video_to_mp3"), callback_data="op:to_mp3")],
            [InlineKeyboardButton(text=t(lang, "btn_audio_compress"), callback_data="op:audcmp")],
            [InlineKeyboardButton(text=t(lang, "btn_video_compress"), callback_data="op:vidcmp")],
            [InlineKeyboardButton(text=t(lang, "m_back"), callback_data="menu:main")],
        ]
    )


def back_to_main_keyboard(lang: str) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text=t(lang, "m_back"), callback_data="menu:main")]
        ]
    )


def rotate_angle_keyboard(batch_id: str, lang: str) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(text=t(lang, "btn_rot_90"), callback_data=f"rot:90:{batch_id}"),
                InlineKeyboardButton(text=t(lang, "btn_rot_180"), callback_data=f"rot:180:{batch_id}"),
                InlineKeyboardButton(text=t(lang, "btn_rot_270"), callback_data=f"rot:270:{batch_id}"),
            ]
        ]
    )


def result_actions_keyboard(res_id: str, lang: str) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(
                    text=t(lang, "btn_rename_file"), callback_data=f"res:rename:{res_id}"
                ),
            ],
            [
                InlineKeyboardButton(
                    text=t(lang, "btn_edit_caption"), callback_data=f"res:caption:{res_id}"
                ),
            ],
            [InlineKeyboardButton(text=t(lang, "m_back"), callback_data="menu:main_new")],
        ]
    )


def admin_keyboard(lang: str) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(
                    text=t(lang, "btn_recent_users"), callback_data="adm:users"
                ),
                InlineKeyboardButton(
                    text=t(lang, "btn_top_actions"), callback_data="adm:top"
                ),
            ],
            [
                InlineKeyboardButton(
                    text=t(lang, "btn_export_csv"), callback_data="adm:export"
                )
            ],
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


def admin_back_keyboard(lang: str) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(
                    text=t(lang, "btn_admin_back"), callback_data="adm:refresh"
                )
            ]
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
            [InlineKeyboardButton(text=t(lang, "btn_img_scan"), callback_data=f"act:imgscan:{bid}")]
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
                [
                    InlineKeyboardButton(text=t(lang, "btn_pdf_to_docx"), callback_data=f"act:pdf2docx:{bid}"),
                    InlineKeyboardButton(text=t(lang, "btn_pdf_to_img"), callback_data=f"act:pdf2img:{bid}"),
                ]
            )
            rows.append(
                [
                    InlineKeyboardButton(text=t(lang, "btn_pdf_split"), callback_data=f"act:pdfsplit:{bid}"),
                    InlineKeyboardButton(text=t(lang, "btn_pdf_compress"), callback_data=f"act:pdfcmp:{bid}"),
                ]
            )
            rows.append(
                [
                    InlineKeyboardButton(text=t(lang, "btn_pdf_rotate"), callback_data=f"act:pdfrot:{bid}"),
                    InlineKeyboardButton(text=t(lang, "btn_pdf_number"), callback_data=f"act:pdfnum:{bid}"),
                ]
            )
            rows.append(
                [InlineKeyboardButton(text=t(lang, "btn_pdf_watermark"), callback_data=f"act:pdfwm:{bid}")]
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

    rows.append([InlineKeyboardButton(text=t(lang, "m_back"), callback_data="menu:main_new")])
    return InlineKeyboardMarkup(inline_keyboard=rows)
