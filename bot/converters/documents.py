from __future__ import annotations

import asyncio
import shutil
import tempfile
from pathlib import Path

import fitz  # PyMuPDF
from pdf2docx import Converter as Pdf2DocxConverter
from pypdf import PdfReader, PdfWriter

_LIBREOFFICE_SEMAPHORE = asyncio.Semaphore(1)


def _find_libreoffice() -> str:
    for candidate in ("soffice", "libreoffice"):
        found = shutil.which(candidate)
        if found:
            return found
    raise RuntimeError(
        "LibreOffice topilmadi. Serverda (Docker) u avtomatik o'rnatiladi."
    )


async def office_to_pdf(input_path: Path, output_dir: Path) -> Path:
    """Convert DOCX/DOC/PPTX/PPT/XLSX/XLS to PDF using headless LibreOffice."""
    soffice = _find_libreoffice()
    async with _LIBREOFFICE_SEMAPHORE:
        with tempfile.TemporaryDirectory(prefix="lo_profile_") as profile_dir:
            profile_uri = Path(profile_dir).as_uri()
            cmd = [
                soffice,
                f"-env:UserInstallation={profile_uri}",
                "--headless",
                "--nologo",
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


def _pdf_to_docx_sync(input_path: Path, output_path: Path) -> Path:
    cv = Pdf2DocxConverter(str(input_path))
    try:
        cv.convert(str(output_path), start=0, end=None)
    finally:
        cv.close()
    return output_path


async def pdf_to_docx(input_path: Path, output_path: Path) -> Path:
    return await asyncio.to_thread(_pdf_to_docx_sync, input_path, output_path)


def _merge_pdfs_sync(input_paths: list[Path], output_path: Path) -> Path:
    writer = PdfWriter()
    for path in input_paths:
        reader = PdfReader(str(path))
        for page in reader.pages:
            writer.add_page(page)
    with open(output_path, "wb") as f:
        writer.write(f)
    return output_path


async def merge_pdfs(input_paths: list[Path], output_path: Path) -> Path:
    return await asyncio.to_thread(_merge_pdfs_sync, input_paths, output_path)


def parse_page_ranges(spec: str, total_pages: int) -> list[int]:
    """Parse 1-based page spec like '1-3, 5, 7-9' into sorted unique 0-based indices."""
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
    return await asyncio.to_thread(_compress_pdf_sync, input_path, output_path)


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
    return await asyncio.to_thread(_unlock_pdf_sync, input_path, output_path, password)
