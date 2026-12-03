# Ko'p funksiyali Telegram bot (fayl konverter va yordamchi): Brainstorm / Discovery Notes
Date: 2026-12-03 · Goal: Talabalar va ishli insonlar uchun ko'p funksiyali fayl/format konverter va qo'shimcha foydali funksiyalarga ega Telegram bot konsepsiyasi, arxitekturasi va MVP rejasini aniqlashtirish.

## Summary / key decisions
- Maqsadli auditoriya: talabalar va ishli insonlar (o'qishda, ishda va kundalik hayotda).
- MVP funksiyalar to'plami (tasdiqlangan):
  1. **Hujjat va slaydlar:** `DOCX ↔ PDF`, `PPTX → PDF`, `Excel → PDF`, PDF birlashtirish (merge), sahifa ajratish (split), siqish (compress), parollash/ochish.
  2. **Rasmlar:** Bir nechta rasmdan bitta PDF yasash, format almashtirish (`HEIC/WEBP/PNG ↔ JPG`), rasm hajmini kichraytirish. *(OCR va orqa fon olib tashlash kiritilmaydi).*
  3. **Audio / Video:** Ovozli xabar / audio leksiyani matnga aylantirish (Voice → Text), videodan audio ajratish (`MP4 → MP3`), video/audio hajmini siqish.
  4. **Kiritilmaydiganlar:** AI xulosa/tarjima, ZIP/RAR arxivlar, QR-kod.

- **UX oqimi:** To'liq avto-aniqlash (Smart Auto-detect), menyusiz. Foydalanuvchi bitta yoki ketma-ket bir nechta fayl/rasm tashlaydi — bot ularni yuborilgan ketma-ketlikda yig'ib (media group + qisqa kutish/debounce orqali) darhol mos amallar tugmalarini chiqaradi (masalan, 10 ta rasm → shu tartibda PDF qilish; bir nechta PDF → birlashtirish).

- **Tillar:** Interfeys — O'zbek (lotin), Rus, Ingliz (`/start` da tanlanadi). Voice → Text — O'zbek, Rus, Ingliz tillarini avtomatik aniqlash.

- **Byudjet va ishga tushirish:** 100% bepul (0\$) va **bugun 24/7** ishga tushishi shart.
- **Monetizatsiya:** Boshida to'liq bepul. Foydalanuvchi ko'payganda pullik Premium versiya yoqiladi (bazada foydalanuvchi/limit/premium uchun zamin tayyor bo'ladi, lekin hozir hamma funksiya ochiq).
- **Muloqot qoidasi:** Nima qilinayotganini foydalanuvchiga qadamma-qadam tushuntirib borish shart.

- **Fayl hajmi limiti:** 20 MB gacha (Telegram Bot API standarti).
- **Mavjud resurslar:** Foydalanuvchida GitHub, Neon.tech (PostgreSQL), Python, Node.js bor. VPS yo'q (tushuntirib beriladi; Hugging Face Spaces Docker + bepul ping orqali 0\$ ga 24/7 joylashtiriladi).

- **Texnik stek:** Python (`aiogram 3`), Neon.tech (PostgreSQL), LibreOffice (`DOCX/PPTX/XLSX → PDF`), `pdf2docx` (`PDF → DOCX`), `PyMuPDF / pypdf` (PDF amallar), `Pillow + pillow-heif` (rasmlar + rasm→PDF), `FFmpeg` (audio/video), Groq Whisper API (bepul Voice → Text), Hugging Face Spaces (Docker, 16GB RAM, 0\$ 24/7) + bepul ping.

- **Admin paneli (`/admin`):** Faqat admin Telegram ID ga ochiladi — foydalanuvchilar statistikasi, kunlik konvertatsiyalar soni va barcha foydalanuvchilarga xabar (broadcast) yuborish.
- **Brending va `@BotFather` Description:** Zamonaviy nom/brend tanlanadi; `/start` bosishdan oldin ko'rinadigan *"What can this bot do?"* (`Description`) matni qisqa, chiroyli va tushunarli qilib tayyorlanadi.

## Q&A log
### Q1 — MVP funksiyalar to'plami
- Asked: 4 ta bo'limdan (Hujjat/slayd, Rasm/OCR, Audio/Video, AI/Bonus) qaysilari 1-versiyaga kirsin?
- Captured:
  - 1-bo'lim (Hujjat va slaydlar) — to'liq ma'qul.
  - 2-bo'lim (Rasmlar) — faqat 1-2 qatorlar ma'qul (rasmlardan PDF yasash, format almashtirish va siqish). OCR va fon olib tashlash kiritilmaydi.
  - 3-bo'lim (Audio/Video: Voice→Text, MP4→MP3, video/audio siqish) — to'liq ma'qul.
  - 4-bo'lim (AI xulosa/tarjima, ZIP/RAR, QR) — kerak emas.
- Flags: (yo'q)

### Q2 — Foydalanuvchi tajribasi (UX oqimi)
- Asked: Bot bilan ishlash avto-aniqlashli (Smart) bo'lsinmi, menyuli bo'lsinmi yoki aralash?
- Captured: 1-variant (to'liq avto-aniqlash) ma'qul. Foydalanuvchi ketma-ket 10 ta rasm tashlasa, bot o'sha ketma-ketlik bo'yicha PDF qilib beradi; qolgan formatlar ham xuddi shunday (ketma-ket tashlangan fayllarni tartib bilan qayta ishlash) ishlaydi.
- Flags: (yo'q)

### Q3 — Tillar (Interfeys va Voice → Text)
- Asked: Interfeys va Voice→Text qaysi tillarda bo'lsin?
- Captured: 3 til (O'zbek lotin, Rus, Ingliz) ma'qul. Foydalanuvchi xarajat/pul sarflash kerak-kerakmasligini so'radi.
- Flags: (Q4 da hal qilindi)

### Q4 — Byudjet, 24/7 ishga tushirish va Monetizatsiya
- Asked: Boshlang'ich byudjet va monetizatsiya (bepul / obuna / Premium) qanday bo'lsin?
- Captured:
  - Boshida hammasi to'liq bepul (0\$) bo'lsin.
  - Foydalanuvchi ko'payganda Premium versiyani yoqib pullik qilinadi (hozircha Premium logikasini ko'rib chiqmaymiz, lekin kelajak uchun tayyor bo'lsin).
  - **Bugun 24/7 ishlaydigan** qilib bepulga ishga tushirish kerak.
  - Har bir qadamda nima qilinayotganini batafsil tushuntirib borish shart.
- Flags: (yo'q)

### Q5 — Hosting (24/7 bepul) va Fayl hajmi limiti
- Asked: Hugging Face Spaces (Docker, 0\$, 16GB RAM) + 20 MB limit ma'qulmi?
- Captured:
  - Foydalanuvchida VPS yo'q (nimaligini so'radi), lekin GitHub, Neon.tech, Python, Node.js bor.
  - 20 MB fayl hajmi limiti yetarli.
- Flags: (yo'q)

### Q6 — Texnik stek va API kalitlar/akkauntlar
- Asked: Python + Neon.tech + Groq API + Hugging Face Spaces steki ma'qulmi va qaysi kalitlar/akkauntlar tayyor?
- Captured:
  - Texnik stek ma'qul.
  - Neon.tech bor (Connection URL olinadi).
  - Telegram Bot Token (`@BotFather`), Groq API key va Hugging Face akkaunti yo'q — birga ochib olinadi.
- Flags:
  - Telegram Bot Token olish -> Foydalanuvchi (`@BotFather`)
  - Neon.tech DATABASE_URL olish -> Foydalanuvchi
  - Groq API key (bepul) yaratish -> Foydalanuvchi
  - Hugging Face akkaunt ochish -> Foydalanuvchi

### Q7 — Admin paneli, brending va oxirgi tekshiruv
- Asked: `/admin` paneli (statistika + broadcast) kerakmi va yana qolib ketgan narsa bormi?
- Captured:
  - `/admin` paneli ma'qul.
  - Botga zamonaviy nom va brend tanlanadi.
  - `/start` bosishdan oldin chiqadigan *"What can this bot do?"* matni qisqacha va chiroyli bo'lishi kerak (bu `@BotFather` dagi `Description` orqali o'rnatiladi).
- Flags:
  - Bot nomi / brendini tasdiqlash -> Foydalanuvchi
  - Admin Telegram ID olish -> Foydalanuvchi

## Open flags (pending input)
- Bot nomi va brendini tanlash -> Foydalanuvchi
- Telegram Bot Token (`@BotFather` dan olish + `Description` o'rnatish) -> Foydalanuvchi
- Admin Telegram ID (masalan, `@userinfobot` dan) -> Foydalanuvchi
- Neon.tech PostgreSQL `DATABASE_URL` olish -> Foydalanuvchi
- Groq API key (bepul, Voice → Text uchun) yaratish -> Foydalanuvchi
- Hugging Face akkaunti ochish (24/7 bepul Docker hosting uchun) -> Foydalanuvchi
