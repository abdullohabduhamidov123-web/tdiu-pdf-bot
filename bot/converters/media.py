from __future__ import annotations

import asyncio
import shutil
from pathlib import Path

import aiohttp

GROQ_TRANSCRIPTION_URL = "https://api.groq.com/openai/v1/audio/transcriptions"
GROQ_SUPPORTED_EXTS = {".flac", ".mp3", ".mp4", ".mpeg", ".mpga", ".m4a", ".ogg", ".wav", ".webm"}

# Limit FFmpeg to 1 concurrent process for 512 MB RAM safety
_FFMPEG_SEMAPHORE = asyncio.Semaphore(1)


def _find_ffmpeg() -> str:
    found = shutil.which("ffmpeg")
    if not found:
        raise RuntimeError(
            "FFmpeg topilmadi. Serverda (Docker) u avtomatik o'rnatiladi."
        )
    return found


async def _run_ffmpeg(args: list[str], timeout: int = 180) -> None:
    ffmpeg = _find_ffmpeg()
    async with _FFMPEG_SEMAPHORE:
        proc = await asyncio.create_subprocess_exec(
            ffmpeg,
            "-y",
            *args,
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.PIPE,
        )
        _, stderr = await asyncio.wait_for(proc.communicate(), timeout=timeout)
        if proc.returncode != 0:
            err_text = stderr.decode(errors="ignore").strip().splitlines()
            short_err = err_text[-1] if err_text else "FFmpeg xatosi"
            raise RuntimeError(short_err)


async def extract_mp3(input_path: Path, output_path: Path) -> Path:
    """Convert any video or audio file to MP3."""
    await _run_ffmpeg(
        ["-i", str(input_path), "-vn", "-acodec", "libmp3lame", "-b:a", "192k", str(output_path)]
    )
    return output_path


async def compress_audio(input_path: Path, output_path: Path) -> Path:
    """Compress audio to compact 64k mono MP3 (ideal for lectures and voice notes)."""
    await _run_ffmpeg(
        [
            "-i",
            str(input_path),
            "-vn",
            "-ac",
            "1",
            "-acodec",
            "libmp3lame",
            "-b:a",
            "64k",
            str(output_path),
        ]
    )
    return output_path


async def compress_video(input_path: Path, output_path: Path) -> Path:
    """Compress video to Telegram-friendly 720p H.264 MP4."""
    await _run_ffmpeg(
        [
            "-i",
            str(input_path),
            "-vf",
            "scale='min(720,iw)':-2",
            "-c:v",
            "libx264",
            "-preset",
            "veryfast",
            "-threads",
            "1",
            "-crf",
            "28",
            "-c:a",
            "aac",
            "-b:a",
            "96k",
            "-movflags",
            "+faststart",
            str(output_path),
        ],
        timeout=300,
    )
    return output_path


async def transcribe_audio_groq(
    input_path: Path,
    api_key: str,
    temp_dir: Path,
) -> str:
    """
    Transcribe voice/audio to text using Groq's free Whisper Large v3 Turbo API.
    Auto-detects Uzbek, Russian, and English.
    """
    if not api_key:
        raise ValueError("GROQ_API_KEY sozlanmagan.")

    audio_path = input_path
    if input_path.suffix.lower() not in GROQ_SUPPORTED_EXTS:
        audio_path = temp_dir / f"{input_path.stem}.mp3"
        await compress_audio(input_path, audio_path)

    headers = {"Authorization": f"Bearer {api_key}"}
    form = aiohttp.FormData()
    form.add_field("model", "whisper-large-v3-turbo")
    form.add_field("response_format", "json")
    form.add_field("temperature", "0")

    with open(audio_path, "rb") as f:
        audio_bytes = f.read()

    form.add_field(
        "file",
        audio_bytes,
        filename=audio_path.name,
        content_type="application/octet-stream",
    )

    timeout = aiohttp.ClientTimeout(total=120)
    async with aiohttp.ClientSession(timeout=timeout) as session:
        async with session.post(GROQ_TRANSCRIPTION_URL, headers=headers, data=form) as resp:
            data = await resp.json(content_type=None)
            if resp.status != 200:
                msg = data.get("error", {}).get("message", str(data))
                raise RuntimeError(f"Groq API ({resp.status}): {msg}")
            return str(data.get("text", "")).strip()
