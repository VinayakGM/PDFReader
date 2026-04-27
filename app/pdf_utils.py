from __future__ import annotations

from pypdf import PdfReader
from app import logger
from app.logger import setup_logger
from app.middleware import logging_middleware


def extract_pdf_pages(file_path: str) -> list[dict]:
    reader = PdfReader(file_path)
    pages: list[dict] = []

    for idx, page in enumerate(reader.pages):
        text = (page.extract_text() or "").strip()
        if text:
            pages.append({"page": idx + 1, "text": text})
    logger.info(f"pdf extracted successfully : {file_path}")
    return pages


def chunk_text(text: str, chunk_size: int, overlap: int) -> list[str]:
    if not text:
        return []
    if overlap >= chunk_size:
        raise ValueError("overlap must be smaller than chunk_size")

    chunks: list[str] = []
    start = 0
    text_len = len(text)

    while start < text_len:
        end = min(start + chunk_size, text_len)
        chunk = text[start:end].strip()
        if chunk:
            chunks.append(chunk)
        if end == text_len:
            break
        start = end - overlap

    return chunks
