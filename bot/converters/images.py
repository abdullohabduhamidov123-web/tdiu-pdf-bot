from __future__ import annotations

import asyncio
from pathlib import Path

from PIL import Image, ImageEnhance, ImageFilter, ImageOps

# Defend against decompression/image bombs (~35MP cap keeps RAM safe on 512 MB hosts)
Image.MAX_IMAGE_PIXELS = 35_000_000
MAX_IMAGES_PER_PDF = 30

try:
    import pillow_heif  # type: ignore

    pillow_heif.register_heif_opener()
except ImportError:
    pass

_IMAGE_SEMAPHORE = asyncio.Semaphore(2)


def _to_rgb(img: Image.Image) -> Image.Image:
    img = ImageOps.exif_transpose(img)
    if img.mode in ("RGBA", "LA") or (img.mode == "P" and "transparency" in img.info):
        background = Image.new("RGB", img.size, (255, 255, 255))
        rgba = img.convert("RGBA")
        background.paste(rgba, mask=rgba.split()[-1])
        return background
    return img.convert("RGB")


def _images_to_pdf_sync(image_paths: list[Path], output_path: Path) -> Path:
    if not image_paths:
        raise ValueError("Rasmlar ro'yxati bo'sh.")
    if len(image_paths) > MAX_IMAGES_PER_PDF:
        raise ValueError(f"Bir safarda maksimum {MAX_IMAGES_PER_PDF} ta rasm birlashtiriladi.")
    pages: list[Image.Image] = []
    try:
        for path in image_paths:
            with Image.open(path) as im:
                rgb = _to_rgb(im)
                # Cap huge phone photos to keep PDF size & RAM reasonable
                if max(rgb.size) > 2200:
                    rgb.thumbnail((2200, 2200), Image.Resampling.LANCZOS)
                pages.append(rgb)
        first, rest = pages[0], pages[1:]
        first.save(
            str(output_path),
            "PDF",
            resolution=150.0,
            save_all=True,
            append_images=rest,
        )
    finally:
        for page in pages:
            page.close()
    return output_path


async def images_to_pdf(image_paths: list[Path], output_path: Path) -> Path:
    async with _IMAGE_SEMAPHORE:
        return await asyncio.to_thread(_images_to_pdf_sync, image_paths, output_path)


def _convert_image_sync(input_path: Path, output_path: Path, fmt: str) -> Path:
    fmt_upper = fmt.upper()
    with Image.open(input_path) as im:
        im = ImageOps.exif_transpose(im)
        if fmt_upper in ("JPG", "JPEG"):
            rgb = _to_rgb(im)
            rgb.save(str(output_path), "JPEG", quality=92, optimize=True)
        elif fmt_upper == "PNG":
            im.save(str(output_path), "PNG", optimize=True)
        elif fmt_upper == "WEBP":
            im.save(str(output_path), "WEBP", quality=88, method=6)
        else:
            raise ValueError(f"Qo'llab-quvvatlanmaydigan format: {fmt}")
    return output_path


async def convert_image(input_path: Path, output_path: Path, fmt: str) -> Path:
    async with _IMAGE_SEMAPHORE:
        return await asyncio.to_thread(_convert_image_sync, input_path, output_path, fmt)


def _compress_image_sync(input_path: Path, output_path: Path) -> Path:
    max_side = 1920
    with Image.open(input_path) as im:
        rgb = _to_rgb(im)
        if max(rgb.size) > max_side:
            rgb.thumbnail((max_side, max_side), Image.Resampling.LANCZOS)
        rgb.save(str(output_path), "JPEG", quality=72, optimize=True, progressive=True)
    return output_path


async def compress_image(input_path: Path, output_path: Path) -> Path:
    async with _IMAGE_SEMAPHORE:
        return await asyncio.to_thread(_compress_image_sync, input_path, output_path)


def _scan_image_sync(input_path: Path, output_path: Path) -> Path:
    """Turn a phone photo of a document/note into a crisp, high-contrast scanned page."""
    with Image.open(input_path) as im:
        rgb = _to_rgb(im)
        if max(rgb.size) > 2200:
            rgb.thumbnail((2200, 2200), Image.Resampling.LANCZOS)
        gray = ImageOps.grayscale(rgb)
        gray = ImageOps.autocontrast(gray, cutoff=2)
        gray = ImageEnhance.Contrast(gray).enhance(1.9)
        gray = ImageEnhance.Brightness(gray).enhance(1.15)
        gray = gray.filter(ImageFilter.SHARPEN)
        # Push near-white paper background to pure white while keeping crisp dark ink
        scanned = gray.point(lambda p: 255 if p > 195 else int(p * 0.85))
        scanned.convert("RGB").save(
            str(output_path), "JPEG", quality=90, optimize=True
        )
    return output_path


async def scan_image(input_path: Path, output_path: Path) -> Path:
    async with _IMAGE_SEMAPHORE:
        return await asyncio.to_thread(_scan_image_sync, input_path, output_path)
