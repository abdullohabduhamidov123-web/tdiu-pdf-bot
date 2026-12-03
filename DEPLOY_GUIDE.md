# Botni 0$ ga 24/7 ishga tushirish yo'riqnomasi

Quyidagi 5 ta oddiy qadam bilan botingiz **bugunoq 24/7 bepul** ishlaydi.

---

## 1-qadam: Telegram Bot yaratish (`@BotFather`)
1. Telegramda **@BotFather** ga kiring va `/newbot` yuboring.
2. Botga zamonaviy nom bering (masalan: `FormaBot` yoki `FaylPro`) va username tanlang (`...bot` bilan tugasin).
3. Berilgan **HTTP API Token** ni saqlab qo'ying → bu sizning `BOT_TOKEN` ingiz.
4. `START` bosishdan oldin chiqadigan *"What can this bot do?"* matnini o'rnatish uchun `@BotFather` da `/setdescription` bosing, botingizni tanlang va quyidagi matnni yuboring:

```text
📄 Hujjatlar: Word ↔ PDF, PowerPoint/Excel → PDF, PDF birlashtirish, ajratish, siqish va parollash
🖼 Rasmlar: Ketma-ket rasmlardan PDF yasash, JPG/PNG/WEBP/HEIC almashtirish va siqish
🎙 Audio/Video: Ovozni matnga o'girish (UZ/RU/EN), MP4 → MP3, hajmni kichraytirish

⚡ Shunchaki fayl yuboring — menyusiz, tez va bepul!
```

5. O'zingizning Telegram ID raqamingizni bilish uchun **@userinfobot** ga `/start` bosing → chiqqan `Id` raqamini saqlang (`ADMIN_IDS`).

---

## 2-qadam: Bepul Groq API kaliti olish (Voice → Text uchun)
1. [console.groq.com](https://console.groq.com) saytiga kiring (Google yoki GitHub orqali 1 klikda).
2. Chap menyudan **API Keys** → **Create API Key** bosing.
3. Chiqqan `gsk_...` kalitni nusxalab oling → bu `GROQ_API_KEY`.

---

## 3-qadam: Neon.tech bazasi URL ini olish
1. [console.neon.tech](https://console.neon.tech) ga kiring, loyihangizni oching.
2. **Connect** tugmasini bosing va **Connection string** ni nusxalang (`postgresql://...`) → bu `DATABASE_URL`.
*(Baza jadvallarini bot birinchi ishga tushganda o'zi avtomatik yaratadi!)*

---

## 4-qadam: 24/7 bepul server — Hugging Face Spaces (16 GB RAM, 0$)
1. [huggingface.co](https://huggingface.co) da bepul akkaunt oching (GitHub bilan ham kirsa bo'ladi).
2. Yuqori o'ng burchakdan **+ New Space** bosing:
   - **Space name:** masalan `telegram-file-bot`
   - **SDK:** **Docker** (Blank) tanlang
   - **Hardware:** **CPU basic · 2 vCPU · 16 GB · FREE**
   - **Visibility:** **Private** (yoki Public — maxfiy kalitlar baribir Secrets da yashirin turadi)
3. Space ochilgach, **Settings → Variables and secrets → New secret** orqali 4 ta maxfiy kalitni qo'shing:
   - `BOT_TOKEN`
   - `DATABASE_URL`
   - `GROQ_API_KEY`
   - `ADMIN_IDS`
4. **Files** bo'limidan (yoki GitHub/git push orqali) ushbu papkadagi barcha fayllarni (`Dockerfile`, `main.py`, `requirements.txt`, `bot/` papkasi) yuklang.
5. 2–3 daqiqada Docker qurilib, tepada yashil **Running** yozuvi chiqadi — botingiz ishlayapti!

---

## 5-qadam: 24/7 o'chmasligi uchun bepul Ping (UptimeRobot)
Hugging Face Spaces 48 soat foydalanilmasa uyquga ketadi. Buni butunlay oldini olish uchun:
1. [uptimerobot.com](https://uptimerobot.com) da bepul akkaunt oching.
2. **Add New Monitor** → **HTTP(s)**:
   - **URL:** `https://<sizning-hf-username>-<space-nomi>.hf.space/health`
   - **Monitoring Interval:** har 5 yoki 15 daqiqa.
3. **Create Monitor** bosing — endi serveringiz hech qachon uyquga ketmaydi va **24/7 bepul** ishlaydi!
