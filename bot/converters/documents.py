from __future__ import annotations

import asyncio
import ipaddress
import shutil
import socket
import tempfile
from pathlib import Path
from urllib.parse import urlparse

import aiohttp
import fitz  # PyMuPDF
from pdf2docx import Converter as Pdf2DocxConverter
from pypdf import PdfReader, PdfWriter

# Concurrency guards to stay well within 512 MB RAM on Render Free
_LIBREOFFICE_SEMAPHORE = asyncio.Semaphore(1)
_HEAVY_PDF_SEMAPHORE = asyncio.Semaphore(2)


def _find_libreoffice() -> str:
    for candidate in ("soffice", "libreoffice"):
        found = shutil.which(candidate)
        if found:
            return found
    raise RuntimeError(
        "LibreOffice topilmadi. Serverda (Docker) u avtomatik o'rnatiladi."
    )


async def office_to_pdf(input_path: Path, output_dir: Path) -> Path:
    """Convert DOCX/DOC/PPTX/PPT/XLSX/XLS/HTML to PDF using headless LibreOffice."""
    soffice = _find_libreoffice()
    async with _LIBREOFFICE_SEMAPHORE:
        with tempfile.TemporaryDirectory(prefix="lo_profile_") as profile_dir:
            profile_uri = Path(profile_dir).as_uri()
            cmd = [
                soffice,
                f"-env:UserInstallation={profile_uri}",
                "--headless",
                "--nologo",
                "--norestore",
                "--nofirststartwizard",
                "--convert-to",
                "pdf",
                "--outdir",
                str(output_dir),
                str(input_path),
            ]
            proc = await asyncio.create_subprocess_exec(
                *cmd,
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE,
            )
            _, stderr = await asyncio.wait_for(proc.communicate(), timeout=120)
            if proc.returncode != 0:
                raise RuntimeError(
                    f"LibreOffice xatosi: {stderr.decode(errors='ignore').strip()}"
                )

    out_pdf = output_dir / f"{input_path.stem}.pdf"
    if not out_pdf.exists():
        pdfs = list(output_dir.glob("*.pdf"))
        if not pdfs:
            raise RuntimeError("PDF fayl yaratilmadi.")
        out_pdf = pdfs[0]
    return out_pdf


def _validate_public_url(url: str) -> str:
    parsed = urlparse(url.strip())
    if parsed.scheme not in ("http", "https") or not parsed.hostname:
        raise ValueError("Noto'g'ri havola. https://... ko'rinishida yuboring.")
    host = parsed.hostname.lower()
    if host in ("localhost", "127.0.0.1", "0.0.0.0", "::1"):
        raise ValueError("Ichki manzillar ruxsat etilmaydi.")
    try:
        infos = socket.getaddrinfo(host, None)
        for info in infos:
            ip_str = info[4][0]
            ip = ipaddress.ip_address(ip_str)
            if ip.is_private or ip.is_loopback or ip.is_link_local or ip.is_reserved:
                raise ValueError("Ichki tarmoq manzili ruxsat etilmaydi.")
    except socket.gaierror as exc:
        raise ValueError("Sayt manzili topilmadi.") from exc
    return url.strip()


async def url_to_pdf(url: str, output_dir: Path) -> Path:
    """Fetch a public web page and render it to PDF."""
    clean_url = await asyncio.to_thread(_validate_public_url, url)
    timeout = aiohttp.ClientTimeout(total=25)
    headers = {"User-Agent": "Mozilla/5.0 (compatible; TDIU-PDF-Bot/1.0)"}

    async with aiohttp.ClientSession(timeout=timeout, headers=headers) as session:
        async with session.get(clean_url, allow_redirects=True) as resp:
            # Re-validate final URL after any redirects to prevent SSRF redirect bypass
            await asyncio.to_thread(_validate_public_url, str(resp.url))
            if resp.status >= 400:
                raise RuntimeError(f"Sayt javob bermadi (HTTP {resp.status}).")
            content = await resp.content.read(5 * 1024 * 1024)  # 5 MB HTML cap
            html_text = content.decode(resp.charset or "utf-8", errors="ignore")

    html_file = output_dir / "webpage.html"
    # Inject base href so relative links/styles resolve where possible
    if "<head" in html_text.lower() and "<base" not in html_text.lower():
        idx = html_text.lower().find("<head")
        close_idx = html_text.find(">", idx)
        if close_idx != -1:
            html_text = (
                html_text[: close_idx + 1]
                + f'<base href="{clean_url}">'
                + html_text[close_idx + 1 :]
            )
    html_file.write_text(html_text, encoding="utf-8")

    # Prefer WeasyPrint if installed for cleaner CSS rendering, else LibreOffice
    try:
        import weasyprint  # type: ignore

        out_pdf = output_dir / "webpage.pdf"
        async with _HEAVY_PDF_SEMAPHORE:
            await asyncio.to_thread(
                lambda: weasyprint.HTML(string=html_text, base_url=clean_url).write_pdf(str(out_pdf))
            )
        if out_pdf.exists() and out_pdf.stat().st_size > 0:
            return out_pdf
    except Exception:
        pass

    return await office_to_pdf(html_file, output_dir)


def _pdf_to_docx_sync(input_path: Path, output_path: Path) -> Path:
    reader = PdfReader(str(input_path))
    if len(reader.pages) > 60:
        raise ValueError("PDF → Word uchun maksimum 60 sahifa qo'llab-quvvatlanadi.")
    cv = Pdf2DocxConverter(str(input_path))
    try:
        cv.convert(str(output_path), start=0, end=None)
    finally:
        cv.close()
    return output_path


async def pdf_to_docx(input_path: Path, output_path: Path) -> Path:
    async with _HEAVY_PDF_SEMAPHORE:
        return await asyncio.to_thread(_pdf_to_docx_sync, input_path, output_path)


def _merge_pdfs_sync(input_paths: list[Path], output_path: Path) -> Path:
    if len(input_paths) > 20:
        raise ValueError("Bir safarda maksimum 20 ta PDF birlashtiriladi.")
    writer = PdfWriter()
    total_pages = 0
    for path in input_paths:
        reader = PdfReader(str(path))
        total_pages += len(reader.pages)
        if total_pages > 300:
            raise ValueError("Birlashtiriladigan PDF'lar jami 300 sahifadan oshmasligi kerak.")
        for page in reader.pages:
            writer.add_page(page)
    with open(output_path, "wb") as f:
        writer.write(f)
    return output_path


async def merge_pdfs(input_paths: list[Path], output_path: Path) -> Path:
    async with _HEAVY_PDF_SEMAPHORE:
        return await asyncio.to_thread(_merge_pdfs_sync, input_paths, output_path)


def parse_page_ranges(spec: str, total_pages: int) -> list[int]:
    """Parse 1-based page spec like '1-3, 5, 7-9' into unique 0-based indices."""
    indices: list[int] = []
    seen: set[int] = set()
    cleaned = spec.replace(" ", "")
    if not cleaned:
        raise ValueError("Bo'sh sahifa diapazoni")

    for part in cleaned.split(","):
        if not part:
            continue
        if "-" in part:
            bounds = part.split("-")
            if len(bounds) != 2 or not bounds[0].isdigit() or not bounds[1].isdigit():
                raise ValueError(f"Noto'g'ri diapazon: {part}")
            start, end = int(bounds[0]), int(bounds[1])
            if start < 1 or end < start or end > total_pages:
                raise ValueError(f"Sahifa chegaradan tashqarida (1..{total_pages})")
            for p in range(start - 1, end):
                if p not in seen:
                    seen.add(p)
                    indices.append(p)
        else:
            if not part.isdigit():
                raise ValueError(f"Noto'g'ri sahifa raqami: {part}")
            p = int(part)
            if p < 1 or p > total_pages:
                raise ValueError(f"Sahifa chegaradan tashqarida (1..{total_pages})")
            if (p - 1) not in seen:
                seen.add(p - 1)
                indices.append(p - 1)

    if not indices:
        raise ValueError("Hech qanday sahifa tanlanmadi")
    return indices


def _split_pdf_sync(input_path: Path, output_path: Path, page_spec: str) -> Path:
    reader = PdfReader(str(input_path))
    indices = parse_page_ranges(page_spec, len(reader.pages))
    writer = PdfWriter()
    for idx in indices:
        writer.add_page(reader.pages[idx])
    with open(output_path, "wb") as f:
        writer.write(f)
    return output_path


async def split_pdf(input_path: Path, output_path: Path, page_spec: str) -> Path:
    async with _HEAVY_PDF_SEMAPHORE:
        return await asyncio.to_thread(_split_pdf_sync, input_path, output_path, page_spec)


def _compress_pdf_sync(input_path: Path, output_path: Path) -> Path:
    doc = fitz.open(str(input_path))
    try:
        doc.save(
            str(output_path),
            garbage=4,
            deflate=True,
            clean=True,
            deflate_images=True,
            deflate_fonts=True,
        )
    finally:
        doc.close()
    return output_path


async def compress_pdf(input_path: Path, output_path: Path) -> Path:
    async with _HEAVY_PDF_SEMAPHORE:
        return await asyncio.to_thread(_compress_pdf_sync, input_path, output_path)


def _rotate_pdf_sync(input_path: Path, output_path: Path, angle: int) -> Path:
    if angle not in (90, 180, 270):
        raise ValueError("Burchak 90, 180 yoki 270 bo'lishi kerak.")
    doc = fitz.open(str(input_path))
    try:
        for page in doc:
            page.set_rotation((page.rotation + angle) % 360)
        doc.save(str(output_path), garbage=3, deflate=True)
    finally:
        doc.close()
    return output_path


async def rotate_pdf(input_path: Path, output_path: Path, angle: int) -> Path:
    async with _HEAVY_PDF_SEMAPHORE:
        return await asyncio.to_thread(_rotate_pdf_sync, input_path, output_path, angle)


def _number_pdf_pages_sync(input_path: Path, output_path: Path) -> Path:
    doc = fitz.open(str(input_path))
    try:
        total = len(doc)
        for idx, page in enumerate(doc, start=1):
            rect = page.rect
            label = f"{idx} / {total}"
            box = fitz.Rect(0, rect.height - 32, rect.width, rect.height - 10)
            page.insert_textbox(
                box,
                label,
                fontsize=10,
                fontname="helv",
                color=(0.35, 0.35, 0.35),
                align=fitz.TEXT_ALIGN_CENTER,
            )
        doc.save(str(output_path), garbage=3, deflate=True)
    finally:
        doc.close()
    return output_path


async def number_pdf_pages(input_path: Path, output_path: Path) -> Path:
    async with _HEAVY_PDF_SEMAPHORE:
        return await asyncio.to_thread(_number_pdf_pages_sync, input_path, output_path)


def _add_watermark_sync(input_path: Path, output_path: Path, text: str) -> Path:
    wm_text = text.strip()[:60]
    if not wm_text:
        raise ValueError("Watermark matni bo'sh bo'lmasligi kerak.")
    doc = fitz.open(str(input_path))
    try:
        for page in doc:
            rect = page.rect
            font_size = max(18, min(48, int(rect.width / max(len(wm_text), 8))))
            # Place light gray watermark across the center of each page
            box = fitz.Rect(
                rect.width * 0.1,
                rect.height * 0.42,
                rect.width * 0.9,
                rect.height * 0.58,
            )
            page.insert_textbox(
                box,
                wm_text,
                fontsize=font_size,
                fontname="helv",
                color=(0.78, 0.78, 0.78),
                align=fitz.TEXT_ALIGN_CENTER,
                overlay=True,
            )
        doc.save(str(output_path), garbage=3, deflate=True)
    finally:
        doc.close()
    return output_path


async def add_watermark_pdf(input_path: Path, output_path: Path, text: str) -> Path:
    async with _HEAVY_PDF_SEMAPHORE:
        return await asyncio.to_thread(_add_watermark_sync, input_path, output_path, text)


def _pdf_to_images_sync(input_path: Path, output_dir: Path, max_pages: int = 20) -> list[Path]:
    doc = fitz.open(str(input_path))
    out_paths: list[Path] = []
    try:
        count = min(len(doc), max_pages)
        matrix = fitz.Matrix(150 / 72, 150 / 72)  # 150 DPI crisp & memory-safe
        for idx in range(count):
            pix = doc[idx].get_pixmap(matrix=matrix, alpha=False)
            out_img = output_dir / f"page_{idx + 1:02d}.jpg"
            pix.save(str(out_img))
            out_paths.append(out_img)
    finally:
        doc.close()
    return out_paths


async def pdf_to_images(input_path: Path, output_dir: Path, max_pages: int = 20) -> list[Path]:
    async with _HEAVY_PDF_SEMAPHORE:
        return await asyncio.to_thread(_pdf_to_images_sync, input_path, output_dir, max_pages)


def _lock_pdf_sync(input_path: Path, output_path: Path, password: str) -> Path:
    reader = PdfReader(str(input_path))
    writer = PdfWriter()
    for page in reader.pages:
        writer.add_page(page)
    writer.encrypt(password)
    with open(output_path, "wb") as f:
        writer.write(f)
    return output_path


async def lock_pdf(input_path: Path, output_path: Path, password: str) -> Path:
    async with _HEAVY_PDF_SEMAPHORE:
        return await asyncio.to_thread(_lock_pdf_sync, input_path, output_path, password)


def _unlock_pdf_sync(input_path: Path, output_path: Path, password: str) -> Path:
    reader = PdfReader(str(input_path))
    if not reader.is_encrypted:
        raise ValueError("PDF parollanmagan.")
    res = reader.decrypt(password)
    if res == 0:
        raise PermissionError("Parol noto'g'ri.")
    writer = PdfWriter()
    for page in reader.pages:
        writer.add_page(page)
    with open(output_path, "wb") as f:
        writer.write(f)
    return output_path


async def unlock_pdf(input_path: Path, output_path: Path, password: str) -> Path:
    async with _HEAVY_PDF_SEMAPHORE:
        return await asyncio.to_thread(_unlock_pdf_sync, input_path, output_path, password)
