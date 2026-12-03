from __future__ import annotations

import asyncio
from pathlib import Path

from PIL import Image, ImageOps

try:
    import pillow_heif  # type: ignore

    pillow_heif.register_heif_opener()
except ImportError:
    pass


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
    pages: list[Image.Image] = []
    try:
        for path in image_paths:
            with Image.open(path) as im:
                pages.append(_to_rgb(im))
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
    return await asyncio.to_thread(_compress_image_sync, input_path, output_path)
