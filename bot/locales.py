from __future__ import annotations

TEXTS: dict[str, dict[str, str]] = {
    "uz": {
        "choose_lang": "🌐 Tilni tanlang / Выберите язык / Choose language:",
        "welcome": (
            "👋 <b>Xush kelibsiz!</b>\n\n"
            "Men sizning tezkor fayl yordamchingizman. Hech qanday menyusiz — shunchaki fayl, rasm, video yoki ovozli xabar yuboring:\n\n"
            "📄 <b>Hujjatlar:</b> Word ↔ PDF, PowerPoint/Excel → PDF, PDF birlashtirish, sahifa ajratish, siqish va parollash\n"
            "🖼 <b>Rasmlar:</b> Ketma-ket rasmlardan tartib bilan PDF yasash, JPG/PNG/WEBP/HEIC almashtirish, siqish\n"
            "🎙 <b>Audio / Video:</b> Ovozli xabarni matnga o'girish (UZ/RU/EN), MP4 → MP3, hajmni kichraytirish\n\n"
            "⚡ <i>Bir nechta rasm yoki PDF'ni ketma-ket tashlasangiz, yuborgan tartibingizda yig'ib beraman!</i>\n"
            "📏 Maksimal fayl hajmi: <b>{max_mb} MB</b>"
        ),
        "help": (
            "ℹ️ <b>Qanday ishlatiladi?</b>\n\n"
            "1️⃣ Istalgan faylni (DOCX, PPTX, XLSX, PDF, JPG, PNG, WEBP, HEIC, MP4, MP3, OGG) menga yuboring.\n"
            "2️⃣ Bir nechta rasm yoki PDF'ni ketma-ket tashlasangiz, men ularni yuborilgan tartibda yig'ib olaman.\n"
            "3️⃣ Pastda chiqqan tugmalardan kerakli amalni bosing — tayyor!\n\n"
            "🌐 Tilni o'zgartirish: /lang"
        ),
        "lang_saved": "✅ Til o'zgartirildi: <b>O'zbekcha</b>",
        "file_too_large": "⚠️ Fayl hajmi <b>{max_mb} MB</b> dan katta. Iltimos, kichikroq fayl yuboring.",
        "unsupported": "⚠️ Bu fayl turi hozircha qo'llab-quvvatlanmaydi. Hujjat, PDF, rasm, audio yoki video yuboring.",
        "batch_ready_images": "🖼 <b>{count} ta rasm</b> qabul qilindi (yuborilgan tartibda). Nima qilamiz?",
        "batch_ready_pdfs": "📑 <b>{count} ta PDF fayl</b> qabul qilindi (yuborilgan tartibda). Nima qilamiz?",
        "batch_ready_office": "📄 <b>{count} ta hujjat</b> qabul qilindi. Nima qilamiz?",
        "batch_ready_audio": "🎙 <b>Audio / Ovozli xabar</b> qabul qilindi. Nima qilamiz?",
        "batch_ready_video": "🎬 <b>Video</b> qabul qilindi. Nima qilamiz?",
        "batch_expired": "⏳ Bu fayllar muddati tugagan. Iltimos, faylni qaytadan yuboring.",
        "processing": "⏳ Ishlanmoqda, biroz kuting...",
        "done": "✅ Tayyor!",
        "error": "❌ Xatolik yuz berdi: <code>{err}</code>",
        "groq_missing": "⚠️ Ovozni matnga o'girish uchun <code>GROQ_API_KEY</code> sozlanmagan.",
        "transcript_header": "📝 <b>Matn (Voice → Text):</b>\n\n",
        "transcript_empty": "⚠️ Ovozda matn aniqlanmadi.",
        "ask_split_pages": (
            "✂️ Qaysi sahifalarni ajratib olay?\n"
            "Masalan: <code>1-3</code> yoki <code>1,3,5-7</code>\n"
            "<i>Bekor qilish uchun /cancel yuboring.</i>"
        ),
        "invalid_pages": "⚠️ Sahifa formati noto'g'ri. Masalan: <code>1-3</code> yoki <code>2,4,6</code>",
        "ask_lock_password": (
            "🔒 PDF ga qo'ymoqchi bo'lgan parolingizni yuboring:\n"
            "<i>Bekor qilish uchun /cancel yuboring.</i>"
        ),
        "ask_unlock_password": (
            "🔓 PDF ni ochish uchun uning parolini yuboring:\n"
            "<i>Bekor qilish uchun /cancel yuboring.</i>"
        ),
        "wrong_password": "❌ Parol noto'g'ri yoki fayl parollanmagan.",
        "cancelled": "❌ Amal bekor qilindi.",
        # Buttons
        "btn_to_pdf": "📄 PDF ga o'tkazish",
        "btn_pdf_to_docx": "📝 Word (DOCX) ga o'tkazish",
        "btn_pdf_merge": "🔗 PDF birlashtirish",
        "btn_pdf_split": "✂️ Sahifa ajratish",
        "btn_pdf_compress": "🗜 PDF siqish",
        "btn_pdf_lock": "🔒 Parol qo'yish",
        "btn_pdf_unlock": "🔓 Parolni ochish",
        "btn_img_to_pdf": "📑 Bitta PDF qilish",
        "btn_to_jpg": "🖼 JPG ga o'tkazish",
        "btn_to_png": "🖼 PNG ga o'tkazish",
        "btn_to_webp": "🖼 WEBP ga o'tkazish",
        "btn_img_compress": "🗜 Rasmni siqish",
        "btn_voice_to_text": "📝 Matnga aylantirish (UZ/RU/EN)",
        "btn_to_mp3": "🎵 MP3 ga o'tkazish",
        "btn_audio_compress": "🗜 Audioni siqish",
        "btn_video_to_mp3": "🎵 MP3 ajratib olish",
        "btn_video_compress": "🗜 Videoni siqish",
        # Admin
        "admin_only": "⛔ Bu buyruq faqat adminlar uchun.",
        "admin_panel": (
            "🛠 <b>Admin panel</b>\n\n"
            "👥 Jami foydalanuvchilar: <b>{total_users}</b>\n"
            "🆕 Bugun qo'shilganlar: <b>{today_users}</b>\n"
            "🔄 Jami konvertatsiyalar: <b>{total_conv}</b>\n"
            "⚡️ Bugungi konvertatsiyalar: <b>{today_conv}</b>"
        ),
        "btn_broadcast": "📢 Hammaga xabar yuborish",
        "btn_refresh": "🔄 Yangilash",
        "ask_broadcast": "📢 Barcha foydalanuvchilarga yuboriladigan xabarni (matn/rasm) yuboring.\n<i>Bekor qilish: /cancel</i>",
        "broadcast_started": "🚀 Xabar tarqatilmoqda ({count} kishiga)...",
        "broadcast_done": "✅ Tarqatish tugadi!\nYuborildi: <b>{ok}</b>\nXatolik/Blok: <b>{fail}</b>",
    },
    "ru": {
        "choose_lang": "🌐 Tilni tanlang / Выберите язык / Choose language:",
        "welcome": (
            "👋 <b>Добро пожаловать!</b>\n\n"
            "Я ваш быстрый помощник по файлам. Без лишних меню — просто отправьте файл, фото, видео или голосовое:\n\n"
            "📄 <b>Документы:</b> Word ↔ PDF, PowerPoint/Excel → PDF, объединение, разделение, сжатие и пароль PDF\n"
            "🖼 <b>Изображения:</b> Сборка фото по порядку в один PDF, конвертация JPG/PNG/WEBP/HEIC, сжатие\n"
            "🎙 <b>Аудио / Видео:</b> Голос в текст (UZ/RU/EN), MP4 → MP3, сжатие видео и аудио\n\n"
            "⚡ <i>Отправьте несколько фото или PDF подряд — я соберу их в точном порядке отправки!</i>\n"
            "📏 Макс. размер файла: <b>{max_mb} МБ</b>"
        ),
        "help": (
            "ℹ️ <b>Как пользоваться?</b>\n\n"
            "1️⃣ Отправьте любой файл (DOCX, PPTX, XLSX, PDF, JPG, PNG, WEBP, HEIC, MP4, MP3, OGG).\n"
            "2️⃣ Несколько фото или PDF подряд будут собраны в точном порядке отправки.\n"
            "3️⃣ Нажмите нужную кнопку под сообщением — готово!\n\n"
            "🌐 Сменить язык: /lang"
        ),
        "lang_saved": "✅ Язык изменён: <b>Русский</b>",
        "file_too_large": "⚠️ Файл больше <b>{max_mb} МБ</b>. Отправьте файл поменьше.",
        "unsupported": "⚠️ Этот тип файла пока не поддерживается. Отправьте документ, PDF, фото, аудио или видео.",
        "batch_ready_images": "🖼 Получено фото: <b>{count}</b> (по порядку). Что делаем?",
        "batch_ready_pdfs": "📑 Получено PDF: <b>{count}</b> (по порядку). Что делаем?",
        "batch_ready_office": "📄 Получено документов: <b>{count}</b>. Что делаем?",
        "batch_ready_audio": "🎙 <b>Аудио / Голосовое</b> получено. Что делаем?",
        "batch_ready_video": "🎬 <b>Видео</b> получено. Что делаем?",
        "batch_expired": "⏳ Срок хранения этих файлов истёк. Отправьте файл заново.",
        "processing": "⏳ Обрабатываю, подождите...",
        "done": "✅ Готово!",
        "error": "❌ Произошла ошибка: <code>{err}</code>",
        "groq_missing": "⚠️ Для расшифровки голоса не настроен <code>GROQ_API_KEY</code>.",
        "transcript_header": "📝 <b>Текст (Голос → Текст):</b>\n\n",
        "transcript_empty": "⚠️ Речь не распознана.",
        "ask_split_pages": (
            "✂️ Какие страницы извлечь?\n"
            "Например: <code>1-3</code> или <code>1,3,5-7</code>\n"
            "<i>Для отмены отправьте /cancel</i>"
        ),
        "invalid_pages": "⚠️ Неверный формат страниц. Пример: <code>1-3</code> или <code>2,4,6</code>",
        "ask_lock_password": (
            "🔒 Введите пароль для защиты PDF:\n"
            "<i>Для отмены отправьте /cancel</i>"
        ),
        "ask_unlock_password": (
            "🔓 Введите пароль для разблокировки PDF:\n"
            "<i>Для отмены отправьте /cancel</i>"
        ),
        "wrong_password": "❌ Неверный пароль или файл не защищён паролем.",
        "cancelled": "❌ Действие отменено.",
        "btn_to_pdf": "📄 В PDF",
        "btn_pdf_to_docx": "📝 В Word (DOCX)",
        "btn_pdf_merge": "🔗 Объединить PDF",
        "btn_pdf_split": "✂️ Извлечь страницы",
        "btn_pdf_compress": "🗜 Сжать PDF",
        "btn_pdf_lock": "🔒 Поставить пароль",
        "btn_pdf_unlock": "🔓 Снять пароль",
        "btn_img_to_pdf": "📑 Собрать в PDF",
        "btn_to_jpg": "🖼 В JPG",
        "btn_to_png": "🖼 В PNG",
        "btn_to_webp": "🖼 В WEBP",
        "btn_img_compress": "🗜 Сжать фото",
        "btn_voice_to_text": "📝 В текст (UZ/RU/EN)",
        "btn_to_mp3": "🎵 В MP3",
        "btn_audio_compress": "🗜 Сжать аудио",
        "btn_video_to_mp3": "🎵 Извлечь MP3",
        "btn_video_compress": "🗜 Сжать видео",
        "admin_only": "⛔ Команда доступна только администраторам.",
        "admin_panel": (
            "🛠 <b>Админ-панель</b>\n\n"
            "👥 Всего пользователей: <b>{total_users}</b>\n"
            "🆕 Новых сегодня: <b>{today_users}</b>\n"
            "🔄 Всего конвертаций: <b>{total_conv}</b>\n"
            "⚡️ Конвертаций сегодня: <b>{today_conv}</b>"
        ),
        "btn_broadcast": "📢 Рассылка всем",
        "btn_refresh": "🔄 Обновить",
        "ask_broadcast": "📢 Отправьте сообщение (текст/фото) для рассылки всем пользователям.\n<i>Отмена: /cancel</i>",
        "broadcast_started": "🚀 Начинаю рассылку ({count} чел.)...",
        "broadcast_done": "✅ Рассылка завершена!\nДоставлено: <b>{ok}</b>\nОшибки/Блок: <b>{fail}</b>",
    },
    "en": {
        "choose_lang": "🌐 Tilni tanlang / Выберите язык / Choose language:",
        "welcome": (
            "👋 <b>Welcome!</b>\n\n"
            "I'm your fast all-in-one file assistant. No menus needed — just drop any file, photo, video, or voice message:\n\n"
            "📄 <b>Documents:</b> Word ↔ PDF, PowerPoint/Excel → PDF, merge/split/compress/lock/unlock PDF\n"
            "🖼 <b>Images:</b> Ordered photos → single PDF, JPG/PNG/WEBP/HEIC conversion, compression\n"
            "🎙 <b>Audio / Video:</b> Voice/Audio to Text (UZ/RU/EN), MP4 → MP3, video & audio compression\n\n"
            "⚡ <i>Send multiple photos or PDFs in a row — I'll process them in the exact order you sent!</i>\n"
            "📏 Max file size: <b>{max_mb} MB</b>"
        ),
        "help": (
            "ℹ️ <b>How to use:</b>\n\n"
            "1️⃣ Send any file (DOCX, PPTX, XLSX, PDF, JPG, PNG, WEBP, HEIC, MP4, MP3, OGG).\n"
            "2️⃣ Multiple photos or PDFs sent sequentially are collected in exact order.\n"
            "3️⃣ Tap the action button below — done!\n\n"
            "🌐 Change language: /lang"
        ),
        "lang_saved": "✅ Language updated: <b>English</b>",
        "file_too_large": "⚠️ File exceeds <b>{max_mb} MB</b>. Please send a smaller file.",
        "unsupported": "⚠️ Unsupported file type. Please send a document, PDF, image, audio, or video.",
        "batch_ready_images": "🖼 Received <b>{count} image(s)</b> (in order). What would you like to do?",
        "batch_ready_pdfs": "📑 Received <b>{count} PDF file(s)</b> (in order). What would you like to do?",
        "batch_ready_office": "📄 Received <b>{count} document(s)</b>. What would you like to do?",
        "batch_ready_audio": "🎙 <b>Audio / Voice</b> received. What would you like to do?",
        "batch_ready_video": "🎬 <b>Video</b> received. What would you like to do?",
        "batch_expired": "⏳ These files have expired. Please send them again.",
        "processing": "⏳ Processing, please wait...",
        "done": "✅ Done!",
        "error": "❌ Error: <code>{err}</code>",
        "groq_missing": "⚠️ <code>GROQ_API_KEY</code> is not configured for Voice → Text.",
        "transcript_header": "📝 <b>Transcript (Voice → Text):</b>\n\n",
        "transcript_empty": "⚠️ No speech detected.",
        "ask_split_pages": (
            "✂️ Which pages should I extract?\n"
            "Example: <code>1-3</code> or <code>1,3,5-7</code>\n"
            "<i>Send /cancel to abort.</i>"
        ),
        "invalid_pages": "⚠️ Invalid page range. Example: <code>1-3</code> or <code>2,4,6</code>",
        "ask_lock_password": (
            "🔒 Send the password you want to protect this PDF with:\n"
            "<i>Send /cancel to abort.</i>"
        ),
        "ask_unlock_password": (
            "🔓 Send the password to unlock this PDF:\n"
            "<i>Send /cancel to abort.</i>"
        ),
        "wrong_password": "❌ Incorrect password or the PDF is not encrypted.",
        "cancelled": "❌ Action cancelled.",
        "btn_to_pdf": "📄 Convert to PDF",
        "btn_pdf_to_docx": "📝 Convert to Word (DOCX)",
        "btn_pdf_merge": "🔗 Merge PDFs",
        "btn_pdf_split": "✂️ Extract Pages",
        "btn_pdf_compress": "🗜 Compress PDF",
        "btn_pdf_lock": "🔒 Add Password",
        "btn_pdf_unlock": "🔓 Remove Password",
        "btn_img_to_pdf": "📑 Combine to PDF",
        "btn_to_jpg": "🖼 Convert to JPG",
        "btn_to_png": "🖼 Convert to PNG",
        "btn_to_webp": "🖼 Convert to WEBP",
        "btn_img_compress": "🗜 Compress Image",
        "btn_voice_to_text": "📝 Voice to Text (UZ/RU/EN)",
        "btn_to_mp3": "🎵 Convert to MP3",
        "btn_audio_compress": "🗜 Compress Audio",
        "btn_video_to_mp3": "🎵 Extract MP3",
        "btn_video_compress": "🗜 Compress Video",
        "admin_only": "⛔ This command is for admins only.",
        "admin_panel": (
            "🛠 <b>Admin Panel</b>\n\n"
            "👥 Total users: <b>{total_users}</b>\n"
            "🆕 New today: <b>{today_users}</b>\n"
            "🔄 Total conversions: <b>{total_conv}</b>\n"
            "⚡️ Conversions today: <b>{today_conv}</b>"
        ),
        "btn_broadcast": "📢 Broadcast to all",
        "btn_refresh": "🔄 Refresh",
        "ask_broadcast": "📢 Send the message (text/photo) to broadcast to all users.\n<i>Cancel: /cancel</i>",
        "broadcast_started": "🚀 Broadcasting to {count} users...",
        "broadcast_done": "✅ Broadcast finished!\nSent: <b>{ok}</b>\nFailed/Blocked: <b>{fail}</b>",
    },
}


def t(lang: str, key: str, **kwargs: object) -> str:
    pack = TEXTS.get(lang, TEXTS["uz"])
    template = pack.get(key, TEXTS["uz"].get(key, key))
    return template.format(**kwargs) if kwargs else template
