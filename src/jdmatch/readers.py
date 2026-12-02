"""Read resume / job description files (PDF, TXT, MD)."""

from __future__ import annotations

from pathlib import Path

from pypdf import PdfReader


def read_text(path: str | Path) -> str:
    path = Path(path)
    if not path.is_file():
        raise FileNotFoundError(f"File not found: {path}")
    if path.suffix.lower() == ".pdf":
        reader = PdfReader(str(path))
        text = "\n".join(page.extract_text() or "" for page in reader.pages)
        if not text.strip():
            raise ValueError(f"No text found in {path.name}. Is it a scanned PDF?")
        return text
    return path.read_text(encoding="utf-8", errors="replace")
