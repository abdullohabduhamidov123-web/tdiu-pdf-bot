from __future__ import annotations

import asyncio
import sys
import tempfile
from pathlib import Path

# Ensure project root is importable
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from bot.batch import BatchManager, CompletedBatch, FileItem
from bot.db import Database
from bot.locales import BOT_BIOS, BOT_DESCRIPTIONS, TEXTS, t
from bot.results import ResultStore
from bot.security import RateLimiter


def test_telegram_profile_limits() -> None:
    for lang, desc in BOT_DESCRIPTIONS.items():
        assert 10 <= len(desc) <= 512, f"Description ({lang}) exceeds 512 chars: {len(desc)}"
    for lang, bio in BOT_BIOS.items():
        assert 10 <= len(bio) <= 120, f"Bio ({lang}) exceeds 120 chars: {len(bio)}"


def test_locale_key_parity() -> None:
    uz_keys = set(TEXTS["uz"].keys())
    for lang in ("ru", "en"):
        other_keys = set(TEXTS[lang].keys())
        missing = uz_keys - other_keys
        assert not missing, f"Missing keys in {lang}: {missing}"
    assert "TDIU" in t("uz", "main_menu_title", max_mb=20)
    assert "@testbot" in t("uz", "done_footer", bot_username="testbot")


def test_keyboards_and_callback_limits() -> None:
    try:
        from bot.keyboards import (
            admin_keyboard,
            back_to_main_keyboard,
            batch_actions_keyboard,
            document_menu_keyboard,
            image_menu_keyboard,
            language_keyboard,
            main_menu_keyboard,
            media_menu_keyboard,
            pdf_menu_keyboard,
            result_actions_keyboard,
            rotate_angle_keyboard,
        )
    except ImportError:
        print("  (aiogram not installed locally — skipping keyboard build test)")
        return

    for lang in ("uz", "ru", "en"):
        kbs = [
            language_keyboard(),
            main_menu_keyboard(lang),
            pdf_menu_keyboard(lang),
            image_menu_keyboard(lang),
            document_menu_keyboard(lang),
            media_menu_keyboard(lang),
            back_to_main_keyboard(lang),
            rotate_angle_keyboard("abc1234567", lang),
            result_actions_keyboard("res1234567", lang),
            admin_keyboard(lang),
        ]
        for cat in ("image", "pdf", "office", "audio", "video"):
            for count in (1, 3):
                items = [FileItem(i, f"fid{i}", f"f{i}.pdf", ".pdf", cat) for i in range(count)]
                kbs.append(batch_actions_keyboard(CompletedBatch("bid1234567", 1, 1, cat, items), lang))

        for kb in kbs:
            for row in kb.inline_keyboard:
                for btn in row:
                    if btn.callback_data:
                        assert len(btn.callback_data.encode("utf-8")) <= 64, (
                            f"callback_data too long: {btn.callback_data}"
                        )


async def test_batch_and_results_memory_bounds() -> None:
    # 1. BatchManager ordering & cap
    bm = BatchManager(wait_seconds=0.05, max_entries=5)
    ready: list[CompletedBatch] = []

    async def on_ready(b: CompletedBatch) -> None:
        ready.append(b)

    await bm.add_item(1, 1, FileItem(30, "f3", "3.jpg", ".jpg", "image"), on_ready)
    await bm.add_item(1, 1, FileItem(10, "f1", "1.jpg", ".jpg", "image"), on_ready)
    await bm.add_item(1, 1, FileItem(20, "f2", "2.jpg", ".jpg", "image"), on_ready)
    await asyncio.sleep(0.15)
    assert len(ready) == 1
    assert [i.message_id for i in ready[0].items] == [10, 20, 30]

    # 2. ResultStore cap
    rs = ResultStore(max_entries=3)
    ids = [rs.save(1, 1, i, f"fid{i}", f"doc_{i}.pdf") for i in range(5)]
    assert rs.get(ids[0]) is None
    assert rs.get(ids[-1]) is not None

    # 3. Database SQLite fallback
    db = Database("")
    await db.init()
    try:
        lang = await db.upsert_user(42, "student", "Test Student", "uz")
        assert lang == "uz"
        await db.log_conversion(42, "pdfmerge", 2)
        stats = await db.get_stats()
        assert stats.total_users >= 1 and stats.total_conversions >= 1
        recent = await db.get_recent_users(limit=10)
        assert len(recent) == 1 and recent[0]["user_id"] == 42 and recent[0]["conv_count"] == 1
        top = await db.get_top_actions(limit=5)
        assert top == [("pdfmerge", 1)]
        exported = await db.get_all_users_for_export()
        assert len(exported) == 1
        assert await db.is_user_banned(42) is False
        await db.set_user_banned(42, True)
        assert await db.is_user_banned(42) is True
        await db.set_user_banned(42, False)
        assert await db.is_user_banned(42) is False
    finally:
        await db.close()
        Path("bot_local.db").unlink(missing_ok=True)


def test_security_rate_limiter() -> None:
    rl = RateLimiter(admin_ids=(777,), max_per_minute=2, stt_daily_limit=1)
    # Normal user: 1st job ok, concurrent 2nd blocked
    assert rl.check_and_acquire(100, "img2pdf") is None
    assert rl.check_and_acquire(100, "img2pdf") == "job_in_progress"
    rl.release(100)
    # 2nd job ok (stt uses daily quota)
    assert rl.check_and_acquire(100, "stt") is None
    rl.release(100)
    # 3rd job in same minute blocked by rate_limited
    assert rl.check_and_acquire(100, "img2pdf") == "rate_limited"
    # Separate user hits stt daily limit on 2nd stt
    assert rl.check_and_acquire(200, "stt") is None
    rl.release(200)
    assert rl.check_and_acquire(200, "stt") == "stt_daily_limit"
    # Admin always bypasses limits
    for _ in range(5):
        assert rl.check_and_acquire(777, "stt") is None


async def test_converters_if_available() -> None:
    try:
        from PIL import Image
        from bot.converters.images import compress_image, convert_image, images_to_pdf, scan_image
        from bot.converters.documents import (
            add_watermark_pdf,
            compress_pdf,
            lock_pdf,
            merge_pdfs,
            number_pdf_pages,
            parse_page_ranges,
            pdf_to_images,
            rotate_pdf,
            split_pdf,
            unlock_pdf,
        )
    except ImportError as exc:
        print(f"  (Skipping heavy converter test locally: {exc})")
        return

    assert parse_page_ranges("1-2, 4", 5) == [0, 1, 3]

    with tempfile.TemporaryDirectory() as tmp:
        d = Path(tmp)
        img1 = d / "p1.png"
        img2 = d / "p2.png"
        Image.new("RGB", (400, 300), (240, 240, 240)).save(img1)
        Image.new("RGB", (400, 300), (220, 220, 220)).save(img2)

        # Image ops
        pdf1 = await images_to_pdf([img1, img2], d / "combined.pdf")
        assert pdf1.exists() and pdf1.stat().st_size > 0
        scanned = await scan_image(img1, d / "scanned.jpg")
        assert scanned.exists() and scanned.stat().st_size > 0
        webp = await convert_image(img1, d / "out.webp", "webp")
        assert webp.exists()
        cmp_img = await compress_image(img1, d / "cmp.jpg")
        assert cmp_img.exists()

        # PDF ops
        merged = await merge_pdfs([pdf1, pdf1], d / "merged.pdf")
        assert merged.exists()
        splitted = await split_pdf(merged, d / "split.pdf", "1-2")
        assert splitted.exists()
        compressed = await compress_pdf(splitted, d / "compressed.pdf")
        assert compressed.exists()
        rotated = await rotate_pdf(compressed, d / "rotated.pdf", 90)
        assert rotated.exists()
        numbered = await number_pdf_pages(rotated, d / "numbered.pdf")
        assert numbered.exists()
        watermarked = await add_watermark_pdf(numbered, d / "wm.pdf", "TDIU")
        assert watermarked.exists()
        imgs = await pdf_to_images(watermarked, d)
        assert len(imgs) == 2
        locked = await lock_pdf(watermarked, d / "locked.pdf", "1234")
        assert locked.exists()
        unlocked = await unlock_pdf(locked, d / "unlocked.pdf", "1234")
        assert unlocked.exists()
        print("  All PDF & Image converters verified end-to-end!")


async def main() -> None:
    test_telegram_profile_limits()
    test_locale_key_parity()
    test_keyboards_and_callback_limits()
    test_security_rate_limiter()
    await test_batch_and_results_memory_bounds()
    await test_converters_if_available()
    print("ALL TESTS PASSED SUCCESSFULLY!")


if __name__ == "__main__":
    asyncio.run(main())
