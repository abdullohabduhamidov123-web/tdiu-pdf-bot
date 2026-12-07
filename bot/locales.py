from __future__ import annotations

# Official TDIU bot Description ("What can this bot do?" before /start, max 512 chars)
BOT_DESCRIPTIONS: dict[str, str] = {
    "uz": (
        "🎓 Toshkent davlat iqtisodiyot universitetining (TDIU) rasmiy PDF va fayl konverter boti.\n\n"
        "📄 PDF amallari: birlashtirish, sahifa ajratish, siqish, aylantirish, raqamlash, watermark, parol\n"
        "🖼 Rasmlar: rasmlardan PDF, PDF → rasm, skaner effekti, JPG/PNG/WEBP, siqish\n"
        "📝 Hujjatlar: Word/Excel/PowerPoint ↔ PDF, URL → PDF\n"
        "🎙 Audio/Video: ovozni matnga o'girish (UZ/RU/EN), MP4 → MP3, siqish\n\n"
        "⚡ Tez, qulay va bepul!"
    ),
    "ru": (
        "🎓 Официальный PDF и файловый бот Ташкентского государственного экономического университета (ТГЭУ).\n\n"
        "📄 PDF: объединение, разделение, сжатие, поворот, нумерация, водяной знак, пароль\n"
        "🖼 Фото: фото → PDF, PDF → фото, эффект сканера, JPG/PNG/WEBP, сжатие\n"
        "📝 Документы: Word/Excel/PowerPoint ↔ PDF, URL → PDF\n"
        "🎙 Аудио/Видео: голос в текст (UZ/RU/EN), MP4 → MP3, сжатие\n\n"
        "⚡ Быстро, удобно и бесплатно!"
    ),
    "en": (
        "🎓 Official PDF & File Converter Bot of Tashkent State University of Economics (TSUE).\n\n"
        "📄 PDF: merge, split, compress, rotate, page numbers, watermark, lock/unlock\n"
        "🖼 Images: photos → PDF, PDF → images, scanner effect, JPG/PNG/WEBP, compress\n"
        "📝 Documents: Word/Excel/PowerPoint ↔ PDF, URL → PDF\n"
        "🎙 Audio/Video: voice to text (UZ/RU/EN), MP4 → MP3, compress\n\n"
        "⚡ Fast, easy, and free!"
    ),
}

# Official TDIU bot Bio / Short Description (profile About section, max 120 chars)
BOT_BIOS: dict[str, str] = {
    "uz": "🎓 TDIU rasmiy PDF va fayl konverter boti | Word/PPTX/Excel ↔ PDF, Skaner, Voice→Text ⚡",
    "ru": "🎓 Официальный PDF-бот ТГЭУ | Word/PPTX/Excel ↔ PDF, Сканер, Голос→Текст ⚡",
    "en": "🎓 Official TSUE PDF & File Bot | Word/PPTX/Excel ↔ PDF, Scanner, Voice→Text ⚡",
}


TEXTS: dict[str, dict[str, str]] = {
    "uz": {
        "choose_lang": "🌐 Tilni tanlang / Выберите язык / Choose language:",
        "main_menu_title": (
            "🎓 <b>TDIU Rasmiy PDF va Fayl Boti</b>\n\n"
            "Quyidagi bo'limlardan kerakli amalni tanlang <b>yoki shunchaki istalgan fayl/rasmni to'g'ridan-to'g'ri yuboring</b> — bot o'zi avtomatik aniqlaydi!\n\n"
            "📏 Maksimal fayl hajmi: <b>{max_mb} MB</b>"
        ),
        "menu_pdf_title": "📄 <b>PDF amallari</b>\n\nKerakli operatsiyani tanlang:",
        "menu_img_title": "🖼 <b>Rasm amallari</b>\n\nKerakli operatsiyani tanlang:",
        "menu_doc_title": "📝 <b>Hujjat konvertatsiya</b>\n\nKerakli formatni tanlang:",
        "menu_media_title": "🎙 <b>Audio / Video amallari</b>\n\nKerakli operatsiyani tanlang:",
        "help": (
            "ℹ️ <b>Qanday ishlatiladi?</b>\n\n"
            "1️⃣ <b>Menyu orqali:</b> /menu orqali kerakli bo'lim va amalni tanlab fayl yuboring.\n"
            "2️⃣ <b>Tezkor (avto-aniqlash):</b> Menyuga kirmasdan ham istalgan fayl, rasm, video yoki ovozli xabarni to'g'ridan-to'g'ri tashlashingiz mumkin.\n"
            "3️⃣ <b>Ketma-ket yuborish:</b> 2–10 ta rasm yoki PDF'ni ketma-ket tashlasangiz, yuborgan tartibingizda yig'ib beraman.\n"
            "4️⃣ <b>Nom va izoh:</b> Tayyor fayl ostidagi tugmalar orqali uning nomini o'zgartirish yoki izoh (description) qo'shish mumkin.\n\n"
            "🌐 Til: /lang · 🏠 Menyu: /menu"
        ),
        "lang_saved": "✅ Til o'zgartirildi: <b>O'zbekcha</b>",
        # Main menu buttons
        "m_pdf": "📄 PDF amallari",
        "m_img": "🖼 Rasm amallari",
        "m_doc": "📝 Hujjat konvertatsiya",
        "m_media": "🎙 Audio / Video",
        "m_help": "ℹ️ Yordam",
        "m_lang": "🌐 Tilni o'zgartirish",
        "m_back": "🏠 Asosiy menyu",
        # PDF submenu buttons
        "btn_pdf_merge": "➕ PDF birlashtirish",
        "btn_pdf_split": "✂️ Sahifa ajratish",
        "btn_pdf_compress": "🗜 PDF siqish",
        "btn_pdf_rotate": "🔄 PDF aylantirish (Rotate)",
        "btn_pdf_number": "🔢 Sahifa raqamlash",
        "btn_pdf_watermark": "💧 Suv belgisi (Watermark)",
        "btn_pdf_lock": "🔒 Parol qo'yish",
        "btn_pdf_unlock": "🔓 Parolni ochish",
        # Image submenu buttons
        "btn_img_to_pdf": "📸 Rasmlardan PDF yasash",
        "btn_pdf_to_img": "🖼 PDF → Rasmlar",
        "btn_img_scan": "📄 Skaner effekti (hujjatdek)",
        "btn_to_jpg": "🖼 JPG ga o'tkazish",
        "btn_to_png": "🖼 PNG ga o'tkazish",
        "btn_to_webp": "🖼 WEBP ga o'tkazish",
        "btn_img_compress": "🗜 Rasmni siqish",
        # Document submenu buttons
        "btn_pdf_to_docx": "📝 PDF → Word (DOCX)",
        "btn_word_to_pdf": "📝 Word → PDF",
        "btn_excel_to_pdf": "📊 Excel → PDF",
        "btn_ppt_to_pdf": "📽 PowerPoint → PDF",
        "btn_url_to_pdf": "🌐 URL / Sayt → PDF",
        "btn_to_pdf": "📄 PDF ga o'tkazish",
        # Audio/Video buttons
        "btn_voice_to_text": "📝 Ovoz / Audio → Matn (UZ/RU/EN)",
        "btn_to_mp3": "🎵 MP3 ga o'tkazish",
        "btn_audio_compress": "🗜 Audioni siqish",
        "btn_video_to_mp3": "🎵 Videodan MP3 ajratish",
        "btn_video_compress": "🗜 Videoni siqish",
        # Rotate angle buttons
        "btn_rot_90": "↪️ 90° o'ngga",
        "btn_rot_180": "🔄 180°",
        "btn_rot_270": "↩️ 90° chapga (270°)",
        # Guided prompts
        "prompt_send_pdf": "📄 Iltimos, <b>PDF fayl</b> yuboring.\n<i>Bekor qilish: /cancel</i>",
        "prompt_send_pdfs": "📑 Birlashtirish uchun <b>2 yoki undan ko'p PDF faylni</b> ketma-ket yuboring (yuborgan tartibingizda birlashadi).\n<i>Bekor qilish: /cancel</i>",
        "prompt_send_images": "🖼 <b>1 yoki bir nechta rasm</b> yuboring (ketma-ket tashlasangiz tartib bilan yig'iladi).\n<i>Bekor qilish: /cancel</i>",
        "prompt_send_word": "📝 <b>Word (.docx / .doc)</b> faylini yuboring.\n<i>Bekor qilish: /cancel</i>",
        "prompt_send_excel": "📊 <b>Excel (.xlsx / .xls)</b> faylini yuboring.\n<i>Bekor qilish: /cancel</i>",
        "prompt_send_ppt": "📽 <b>PowerPoint (.pptx / .ppt)</b> faylini yuboring.\n<i>Bekor qilish: /cancel</i>",
        "prompt_send_url": "🌐 PDF ga aylantirmoqchi bo'lgan <b>sayt havolasini (URL)</b> yuboring:\nMasalan: <code>https://tsue.uz</code>\n<i>Bekor qilish: /cancel</i>",
        "prompt_send_audio": "🎙 <b>Ovozli xabar</b> yoki <b>audio fayl</b> yuboring.\n<i>Bekor qilish: /cancel</i>",
        "prompt_send_video": "🎬 <b>Video fayl</b> yuboring.\n<i>Bekor qilish: /cancel</i>",
        "ask_rotate_angle": "🔄 PDF sahifalarini necha gradusga aylantiray?",
        "ask_watermark_text": "💧 Sahifalar ustiga yoziladigan <b>suv belgisi (watermark)</b> matnini yuboring:\nMasalan: <code>TDIU</code>\n<i>Bekor qilish: /cancel</i>",
        "ask_split_pages": (
            "✂️ Qaysi sahifalarni ajratib olay?\n"
            "Masalan: <code>1-3</code> yoki <code>1,3,5-7</code>\n"
            "<i>Bekor qilish: /cancel</i>"
        ),
        "invalid_pages": "⚠️ Sahifa formati noto'g'ri. Masalan: <code>1-3</code> yoki <code>2,4,6</code>",
        "ask_lock_password": "🔒 PDF ga qo'ymoqchi bo'lgan <b>parolni</b> yuboring:\n<i>Bekor qilish: /cancel</i>",
        "ask_unlock_password": "🔓 PDF ni ochish uchun uning <b>parolini</b> yuboring:\n<i>Bekor qilish: /cancel</i>",
        "wrong_password": "❌ Parol noto'g'ri yoki fayl parollanmagan.",
        "wrong_file_type": "⚠️ Kutilgan fayl turi mos kelmadi. Iltimos, to'g'ri fayl yuboring yoki /cancel bosing.",
        "need_two_pdfs": "⚠️ Birlashtirish uchun kamida <b>2 ta PDF fayl</b> ketma-ket yuboring.",
        # Auto-detect batch prompts
        "file_too_large": "⚠️ Fayl hajmi <b>{max_mb} MB</b> dan katta. Iltimos, kichikroq fayl yuboring.",
        "unsupported": "⚠️ Bu fayl turi qo'llab-quvvatlanmaydi. Hujjat, PDF, rasm, audio yoki video yuboring (yoki /menu).",
        "batch_ready_images": "🖼 <b>{count} ta rasm</b> qabul qilindi (yuborilgan tartibda). Nima qilamiz?",
        "batch_ready_pdfs": "📑 <b>{count} ta PDF fayl</b> qabul qilindi (yuborilgan tartibda). Nima qilamiz?",
        "batch_ready_office": "📄 <b>{count} ta hujjat</b> qabul qilindi. Nima qilamiz?",
        "batch_ready_audio": "🎙 <b>Audio / Ovozli xabar</b> qabul qilindi. Nima qilamiz?",
        "batch_ready_video": "🎬 <b>Video</b> qabul qilindi. Nima qilamiz?",
        "batch_expired": "⏳ Bu fayl muddati tugagan. Iltimos, qaytadan yuboring.",
        "processing": "⏳ Ishlanmoqda, biroz kuting...",
        "done_footer": "✅ Tayyor!\n\n🤖 @{bot_username} orqali tayyorlandi",
        "custom_caption_footer": "{caption}\n\n✅ Tayyor! · 🤖 @{bot_username}",
        "pdf_to_img_note": "ℹ️ Eslatma: ko'p sahifali PDF'dan birinchi {count} ta sahifa rasmga aylantirildi.",
        "error": "❌ Xatolik yuz berdi: <code>{err}</code>",
        "groq_missing": "⚠️ Ovozni matnga o'girish uchun <code>GROQ_API_KEY</code> sozlanmagan.",
        "transcript_header": "📝 <b>Matn (Voice → Text):</b>\n\n",
        "transcript_empty": "⚠️ Ovozda matn aniqlanmadi.",
        "cancelled": "❌ Amal bekor qilindi.",
        # Post-result rename & caption
        "btn_rename_file": "✏️ Fayl nomini o'zgartirish",
        "btn_edit_caption": "📝 Izoh (description) qo'shish",
        "ask_new_filename": (
            "✏️ Fayl uchun <b>yangi nom</b> yuboring (formatni yozish shart emas, o'zi saqlanadi):\n"
            "Masalan: <code>Kurs_ishi_2026</code>\n<i>Bekor qilish: /cancel</i>"
        ),
        "ask_new_caption": (
            "📝 Fayl ostiga yoziladigan <b>izoh (description)</b> matnini yuboring:\n"
            "Masalan: <code>Iqtisodiyot nazariyasi 3-ma'ruza</code>\n<i>Bekor qilish: /cancel</i>"
        ),
        "caption_updated": "✅ Izoh qo'shildi!",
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
        "btn_recent_users": "👥 Oxirgi foydalanuvchilar",
        "btn_top_actions": "📊 Top funksiyalar",
        "btn_export_csv": "📥 Ro'yxatni yuklash (.csv)",
        "btn_admin_back": "⬅️ Admin panelga qaytish",
        "recent_users_title": "👥 <b>Oxirgi faol foydalanuvchilar (Top 20):</b>\n\n",
        "top_actions_title": "📊 <b>Eng ko'p ishlatilgan funksiyalar:</b>\n\n",
        "no_data": "Hozircha ma'lumot yo'q.",
        "export_csv_caption": "📥 Barcha foydalanuvchilar ro'yxati ({count} kishi) — Excel'da ochiladi.",
        "ask_broadcast": "📢 Barcha foydalanuvchilarga yuboriladigan xabarni (matn/rasm) yuboring.\n<i>Bekor qilish: /cancel</i>",
        "broadcast_started": "🚀 Xabar tarqatilmoqda ({count} kishiga)...",
        "broadcast_done": "✅ Tarqatish tugadi!\nYuborildi: <b>{ok}</b>\nXatolik/Blok: <b>{fail}</b>",
        # Security messages
        "rate_limited": "⏳ Juda tez so'rov yuboryapsiz. Iltimos, 1 daqiqa kutib qayta urinib ko'ring.",
        "job_in_progress": "⏳ Oldingi faylingiz hali ishlanmoqda. Tugashini kuting.",
        "stt_daily_limit": "⚠️ Ovozni matnga o'girish bo'yicha kunlik bepul limit (15 ta) tugadi. Ertaga yana foydalanishingiz mumkin.",
        "user_banned": "⛔ Sizning botdan foydalanish huquqingiz cheklangan.",
        "admin_ban_usage": "ℹ️ Foydalanish: <code>/ban 123456789</code> yoki <code>/unban 123456789</code>",
        "admin_banned_ok": "🚫 Foydalanuvchi <code>{uid}</code> bloklandi.",
        "admin_unbanned_ok": "✅ Foydalanuvchi <code>{uid}</code> blokdan chiqarildi.",
    },
    "ru": {
        "choose_lang": "🌐 Tilni tanlang / Выберите язык / Choose language:",
        "main_menu_title": (
            "🎓 <b>Официальный PDF-бот ТГЭУ</b>\n\n"
            "Выберите нужный раздел ниже <b>или просто отправьте любой файл/фото напрямую</b> — бот определит его автоматически!\n\n"
            "📏 Макс. размер файла: <b>{max_mb} МБ</b>"
        ),
        "menu_pdf_title": "📄 <b>Операции с PDF</b>\n\nВыберите нужное действие:",
        "menu_img_title": "🖼 <b>Операции с изображениями</b>\n\nВыберите нужное действие:",
        "menu_doc_title": "📝 <b>Конвертация документов</b>\n\nВыберите нужный формат:",
        "menu_media_title": "🎙 <b>Аудио / Видео</b>\n\nВыберите нужное действие:",
        "help": (
            "ℹ️ <b>Как пользоваться?</b>\n\n"
            "1️⃣ <b>Через меню:</b> /menu — выберите раздел и отправьте файл.\n"
            "2️⃣ <b>Авто-режим:</b> просто отправьте любой файл, фото, видео или голосовое напрямую.\n"
            "3️⃣ <b>Несколько файлов подряд:</b> фото и PDF собираются в точном порядке отправки.\n"
            "4️⃣ <b>Имя и описание:</b> после обработки можно переименовать файл или добавить подпись.\n\n"
            "🌐 Язык: /lang · 🏠 Меню: /menu"
        ),
        "lang_saved": "✅ Язык изменён: <b>Русский</b>",
        "m_pdf": "📄 Операции с PDF",
        "m_img": "🖼 Операции с фото",
        "m_doc": "📝 Конвертация документов",
        "m_media": "🎙 Аудио / Видео",
        "m_help": "ℹ️ Помощь",
        "m_lang": "🌐 Сменить язык",
        "m_back": "🏠 Главное меню",
        "btn_pdf_merge": "➕ Объединить PDF",
        "btn_pdf_split": "✂️ Извлечь страницы",
        "btn_pdf_compress": "🗜 Сжать PDF",
        "btn_pdf_rotate": "🔄 Повернуть PDF",
        "btn_pdf_number": "🔢 Нумерация страниц",
        "btn_pdf_watermark": "💧 Водяной знак",
        "btn_pdf_lock": "🔒 Поставить пароль",
        "btn_pdf_unlock": "🔓 Снять пароль",
        "btn_img_to_pdf": "📸 Фото → PDF",
        "btn_pdf_to_img": "🖼 PDF → Фото",
        "btn_img_scan": "📄 Эффект сканера",
        "btn_to_jpg": "🖼 В JPG",
        "btn_to_png": "🖼 В PNG",
        "btn_to_webp": "🖼 В WEBP",
        "btn_img_compress": "🗜 Сжать фото",
        "btn_pdf_to_docx": "📝 PDF → Word (DOCX)",
        "btn_word_to_pdf": "📝 Word → PDF",
        "btn_excel_to_pdf": "📊 Excel → PDF",
        "btn_ppt_to_pdf": "📽 PowerPoint → PDF",
        "btn_url_to_pdf": "🌐 URL / Сайт → PDF",
        "btn_to_pdf": "📄 В PDF",
        "btn_voice_to_text": "📝 Голос / Аудио → Текст (UZ/RU/EN)",
        "btn_to_mp3": "🎵 В MP3",
        "btn_audio_compress": "🗜 Сжать аудио",
        "btn_video_to_mp3": "🎵 Извлечь MP3 из видео",
        "btn_video_compress": "🗜 Сжать видео",
        "btn_rot_90": "↪️ 90° вправо",
        "btn_rot_180": "🔄 180°",
        "btn_rot_270": "↩️ 90° влево (270°)",
        "prompt_send_pdf": "📄 Отправьте <b>PDF файл</b>.\n<i>Отмена: /cancel</i>",
        "prompt_send_pdfs": "📑 Отправьте подряд <b>2 или более PDF файла</b> (объединятся в порядке отправки).\n<i>Отмена: /cancel</i>",
        "prompt_send_images": "🖼 Отправьте <b>1 или несколько фото</b> подряд.\n<i>Отмена: /cancel</i>",
        "prompt_send_word": "📝 Отправьте файл <b>Word (.docx / .doc)</b>.\n<i>Отмена: /cancel</i>",
        "prompt_send_excel": "📊 Отправьте файл <b>Excel (.xlsx / .xls)</b>.\n<i>Отмена: /cancel</i>",
        "prompt_send_ppt": "📽 Отправьте файл <b>PowerPoint (.pptx / .ppt)</b>.\n<i>Отмена: /cancel</i>",
        "prompt_send_url": "🌐 Отправьте <b>ссылку (URL)</b> на страницу:\nПример: <code>https://tsue.uz</code>\n<i>Отмена: /cancel</i>",
        "prompt_send_audio": "🎙 Отправьте <b>голосовое</b> или <b>аудиофайл</b>.\n<i>Отмена: /cancel</i>",
        "prompt_send_video": "🎬 Отправьте <b>видеофайл</b>.\n<i>Отмена: /cancel</i>",
        "ask_rotate_angle": "🔄 На сколько градусов повернуть страницы PDF?",
        "ask_watermark_text": "💧 Введите текст <b>водяного знака</b>:\nПример: <code>TDIU</code>\n<i>Отмена: /cancel</i>",
        "ask_split_pages": "✂️ Какие страницы извлечь?\nПример: <code>1-3</code> или <code>1,3,5-7</code>\n<i>Отмена: /cancel</i>",
        "invalid_pages": "⚠️ Неверный формат страниц. Пример: <code>1-3</code> или <code>2,4,6</code>",
        "ask_lock_password": "🔒 Введите <b>пароль</b> для защиты PDF:\n<i>Отмена: /cancel</i>",
        "ask_unlock_password": "🔓 Введите <b>пароль</b> для снятия защиты PDF:\n<i>Отмена: /cancel</i>",
        "wrong_password": "❌ Неверный пароль или файл не защищён паролем.",
        "wrong_file_type": "⚠️ Неподходящий тип файла. Отправьте нужный файл или нажмите /cancel.",
        "need_two_pdfs": "⚠️ Для объединения отправьте минимум <b>2 PDF файла</b> подряд.",
        "file_too_large": "⚠️ Файл больше <b>{max_mb} МБ</b>. Отправьте файл поменьше.",
        "unsupported": "⚠️ Этот тип файла не поддерживается. Отправьте документ, PDF, фото, аудио или видео (или /menu).",
        "batch_ready_images": "🖼 Получено фото: <b>{count}</b> (по порядку). Что делаем?",
        "batch_ready_pdfs": "📑 Получено PDF: <b>{count}</b> (по порядку). Что делаем?",
        "batch_ready_office": "📄 Получено документов: <b>{count}</b>. Что делаем?",
        "batch_ready_audio": "🎙 <b>Аудио / Голосовое</b> получено. Что делаем?",
        "batch_ready_video": "🎬 <b>Видео</b> получено. Что делаем?",
        "batch_expired": "⏳ Срок хранения файла истёк. Отправьте файл заново.",
        "processing": "⏳ Обрабатываю, подождите...",
        "done_footer": "✅ Готово!\n\n🤖 Создано через @{bot_username}",
        "custom_caption_footer": "{caption}\n\n✅ Готово! · 🤖 @{bot_username}",
        "pdf_to_img_note": "ℹ️ Примечание: из многостраничного PDF конвертированы первые {count} страниц.",
        "error": "❌ Произошла ошибка: <code>{err}</code>",
        "groq_missing": "⚠️ Для расшифровки голоса не настроен <code>GROQ_API_KEY</code>.",
        "transcript_header": "📝 <b>Текст (Голос → Текст):</b>\n\n",
        "transcript_empty": "⚠️ Речь не распознана.",
        "cancelled": "❌ Действие отменено.",
        "btn_rename_file": "✏️ Переименовать файл",
        "btn_edit_caption": "📝 Добавить описание",
        "ask_new_filename": "✏️ Введите <b>новое имя файла</b> (расширение сохранится автоматически):\nПример: <code>Kursovaya_2026</code>\n<i>Отмена: /cancel</i>",
        "ask_new_caption": "📝 Введите <b>описание (подпись)</b> к файлу:\n<i>Отмена: /cancel</i>",
        "caption_updated": "✅ Описание обновлено!",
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
        "btn_recent_users": "👥 Последние пользователи",
        "btn_top_actions": "📊 Топ функций",
        "btn_export_csv": "📥 Выгрузить список (.csv)",
        "btn_admin_back": "⬅️ Назад в админ-панель",
        "recent_users_title": "👥 <b>Последние активные пользователи (Топ 20):</b>\n\n",
        "top_actions_title": "📊 <b>Самые популярные функции:</b>\n\n",
        "no_data": "Пока нет данных.",
        "export_csv_caption": "📥 Список всех пользователей ({count} чел.) — открывается в Excel.",
        "ask_broadcast": "📢 Отправьте сообщение (текст/фото) для рассылки всем.\n<i>Отмена: /cancel</i>",
        "broadcast_started": "🚀 Начинаю рассылку ({count} чел.)...",
        "broadcast_done": "✅ Рассылка завершена!\nДоставлено: <b>{ok}</b>\nОшибки/Блок: <b>{fail}</b>",
        "rate_limited": "⏳ Слишком много запросов. Подождите 1 минуту и попробуйте снова.",
        "job_in_progress": "⏳ Ваш предыдущий файл ещё обрабатывается. Дождитесь завершения.",
        "stt_daily_limit": "⚠️ Дневной бесплатный лимит расшифровки голоса (15) исчерпан. Попробуйте завтра.",
        "user_banned": "⛔ Доступ к боту для вас ограничен.",
        "admin_ban_usage": "ℹ️ Использование: <code>/ban 123456789</code> или <code>/unban 123456789</code>",
        "admin_banned_ok": "🚫 Пользователь <code>{uid}</code> заблокирован.",
        "admin_unbanned_ok": "✅ Пользователь <code>{uid}</code> разблокирован.",
    },
    "en": {
        "choose_lang": "🌐 Tilni tanlang / Выберите язык / Choose language:",
        "main_menu_title": (
            "🎓 <b>Official TSUE PDF & File Bot</b>\n\n"
            "Choose a category below <b>or simply drop any file/photo directly</b> — I'll detect it automatically!\n\n"
            "📏 Max file size: <b>{max_mb} MB</b>"
        ),
        "menu_pdf_title": "📄 <b>PDF Operations</b>\n\nChoose an operation:",
        "menu_img_title": "🖼 <b>Image Operations</b>\n\nChoose an operation:",
        "menu_doc_title": "📝 <b>Convert Documents</b>\n\nChoose a format:",
        "menu_media_title": "🎙 <b>Audio / Video</b>\n\nChoose an operation:",
        "help": (
            "ℹ️ <b>How to use?</b>\n\n"
            "1️⃣ <b>Menu mode:</b> use /menu to pick a tool and send your file.\n"
            "2️⃣ <b>Auto-detect mode:</b> drop any document, PDF, photo, audio, or video directly.\n"
            "3️⃣ <b>Batch mode:</b> multiple photos or PDFs sent sequentially keep their exact order.\n"
            "4️⃣ <b>Rename & Caption:</b> tap buttons under any result to rename the file or add a description.\n\n"
            "🌐 Language: /lang · 🏠 Menu: /menu"
        ),
        "lang_saved": "✅ Language updated: <b>English</b>",
        "m_pdf": "📄 PDF Operations",
        "m_img": "🖼 Image Operations",
        "m_doc": "📝 Convert Documents",
        "m_media": "🎙 Audio / Video",
        "m_help": "ℹ️ Help",
        "m_lang": "🌐 Change Language",
        "m_back": "🏠 Main Menu",
        "btn_pdf_merge": "➕ Merge PDF files",
        "btn_pdf_split": "✂️ Extract Pages",
        "btn_pdf_compress": "🗜 Compress PDF",
        "btn_pdf_rotate": "🔄 Rotate PDF",
        "btn_pdf_number": "🔢 Page Numbering",
        "btn_pdf_watermark": "💧 Add Watermark",
        "btn_pdf_lock": "🔒 Add Password",
        "btn_pdf_unlock": "🔓 Remove Password",
        "btn_img_to_pdf": "📸 Photos to PDF",
        "btn_pdf_to_img": "🖼 PDF to Images",
        "btn_img_scan": "📄 Turn Photo into Scan",
        "btn_to_jpg": "🖼 Convert to JPG",
        "btn_to_png": "🖼 Convert to PNG",
        "btn_to_webp": "🖼 Convert to WEBP",
        "btn_img_compress": "🗜 Compress Image",
        "btn_pdf_to_docx": "📝 PDF → Word (DOCX)",
        "btn_word_to_pdf": "📝 Word → PDF",
        "btn_excel_to_pdf": "📊 Excel → PDF",
        "btn_ppt_to_pdf": "📽 PowerPoint → PDF",
        "btn_url_to_pdf": "🌐 URL / Webpage → PDF",
        "btn_to_pdf": "📄 Convert to PDF",
        "btn_voice_to_text": "📝 Voice / Audio → Text (UZ/RU/EN)",
        "btn_to_mp3": "🎵 Convert to MP3",
        "btn_audio_compress": "🗜 Compress Audio",
        "btn_video_to_mp3": "🎵 Extract MP3 from Video",
        "btn_video_compress": "🗜 Compress Video",
        "btn_rot_90": "↪️ 90° Right",
        "btn_rot_180": "🔄 180°",
        "btn_rot_270": "↩️ 90° Left (270°)",
        "prompt_send_pdf": "📄 Please send a <b>PDF file</b>.\n<i>Cancel: /cancel</i>",
        "prompt_send_pdfs": "📑 Send <b>2 or more PDF files</b> in order.\n<i>Cancel: /cancel</i>",
        "prompt_send_images": "🖼 Send <b>1 or more images</b> in order.\n<i>Cancel: /cancel</i>",
        "prompt_send_word": "📝 Send a <b>Word (.docx / .doc)</b> file.\n<i>Cancel: /cancel</i>",
        "prompt_send_excel": "📊 Send an <b>Excel (.xlsx / .xls)</b> file.\n<i>Cancel: /cancel</i>",
        "prompt_send_ppt": "📽 Send a <b>PowerPoint (.pptx / .ppt)</b> file.\n<i>Cancel: /cancel</i>",
        "prompt_send_url": "🌐 Send the <b>URL</b> to convert to PDF:\nExample: <code>https://tsue.uz</code>\n<i>Cancel: /cancel</i>",
        "prompt_send_audio": "🎙 Send a <b>voice message</b> or <b>audio file</b>.\n<i>Cancel: /cancel</i>",
        "prompt_send_video": "🎬 Send a <b>video file</b>.\n<i>Cancel: /cancel</i>",
        "ask_rotate_angle": "🔄 Choose rotation angle:",
        "ask_watermark_text": "💧 Send the <b>watermark text</b>:\nExample: <code>TSUE</code>\n<i>Cancel: /cancel</i>",
        "ask_split_pages": "✂️ Which pages should I extract?\nExample: <code>1-3</code> or <code>1,3,5-7</code>\n<i>Cancel: /cancel</i>",
        "invalid_pages": "⚠️ Invalid page range. Example: <code>1-3</code> or <code>2,4,6</code>",
        "ask_lock_password": "🔒 Send the <b>password</b> to lock this PDF:\n<i>Cancel: /cancel</i>",
        "ask_unlock_password": "🔓 Send the <b>password</b> to unlock this PDF:\n<i>Cancel: /cancel</i>",
        "wrong_password": "❌ Incorrect password or the PDF is not encrypted.",
        "wrong_file_type": "⚠️ Unexpected file type. Please send the requested file or /cancel.",
        "need_two_pdfs": "⚠️ Please send at least <b>2 PDF files</b> sequentially to merge.",
        "file_too_large": "⚠️ File exceeds <b>{max_mb} MB</b>. Please send a smaller file.",
        "unsupported": "⚠️ Unsupported file type. Send a document, PDF, image, audio, or video (or /menu).",
        "batch_ready_images": "🖼 Received <b>{count} image(s)</b> (in order). What would you like to do?",
        "batch_ready_pdfs": "📑 Received <b>{count} PDF file(s)</b> (in order). What would you like to do?",
        "batch_ready_office": "📄 Received <b>{count} document(s)</b>. What would you like to do?",
        "batch_ready_audio": "🎙 <b>Audio / Voice</b> received. What would you like to do?",
        "batch_ready_video": "🎬 <b>Video</b> received. What would you like to do?",
        "batch_expired": "⏳ This file has expired. Please send it again.",
        "processing": "⏳ Processing, please wait...",
        "done_footer": "✅ Done!\n\n🤖 Created with @{bot_username}",
        "custom_caption_footer": "{caption}\n\n✅ Done! · 🤖 @{bot_username}",
        "pdf_to_img_note": "ℹ️ Note: converted the first {count} pages of this PDF to images.",
        "error": "❌ Error: <code>{err}</code>",
        "groq_missing": "⚠️ <code>GROQ_API_KEY</code> is not configured for Voice → Text.",
        "transcript_header": "📝 <b>Transcript (Voice → Text):</b>\n\n",
        "transcript_empty": "⚠️ No speech detected.",
        "cancelled": "❌ Action cancelled.",
        "btn_rename_file": "✏️ Rename file",
        "btn_edit_caption": "📝 Add description",
        "ask_new_filename": "✏️ Send the <b>new file name</b> (extension is kept automatically):\nExample: <code>Thesis_2026</code>\n<i>Cancel: /cancel</i>",
        "ask_new_caption": "📝 Send the <b>description (caption)</b> for this file:\n<i>Cancel: /cancel</i>",
        "caption_updated": "✅ Description updated!",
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
        "btn_recent_users": "👥 Recent Users",
        "btn_top_actions": "📊 Top Features",
        "btn_export_csv": "📥 Export Users (.csv)",
        "btn_admin_back": "⬅️ Back to Admin Panel",
        "recent_users_title": "👥 <b>Most Recently Active Users (Top 20):</b>\n\n",
        "top_actions_title": "📊 <b>Most Used Features:</b>\n\n",
        "no_data": "No data yet.",
        "export_csv_caption": "📥 All users export ({count} users) — opens in Excel.",
        "ask_broadcast": "📢 Send the message (text/photo) to broadcast to all users.\n<i>Cancel: /cancel</i>",
        "broadcast_started": "🚀 Broadcasting to {count} users...",
        "broadcast_done": "✅ Broadcast finished!\nSent: <b>{ok}</b>\nFailed/Blocked: <b>{fail}</b>",
        "rate_limited": "⏳ Too many requests. Please wait 1 minute and try again.",
        "job_in_progress": "⏳ Your previous file is still being processed. Please wait.",
        "stt_daily_limit": "⚠️ Daily free Voice → Text limit (15) reached. Please try again tomorrow.",
        "user_banned": "⛔ Your access to this bot has been restricted.",
        "admin_ban_usage": "ℹ️ Usage: <code>/ban 123456789</code> or <code>/unban 123456789</code>",
        "admin_banned_ok": "🚫 User <code>{uid}</code> has been banned.",
        "admin_unbanned_ok": "✅ User <code>{uid}</code> has been unbanned.",
    },
}


def t(lang: str, key: str, **kwargs: object) -> str:
    pack = TEXTS.get(lang, TEXTS["uz"])
    template = pack.get(key, TEXTS["uz"].get(key, key))
    return template.format(**kwargs) if kwargs else template
