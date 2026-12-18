"""Document extraction and chunking for CampusPulse AI."""
from __future__ import annotations

import io
import re
from typing import Any


def extract_text(filename: str, data: bytes) -> str:
    """Extract selectable text from PDF, TXT, DOCX, or PPTX files."""
    ext = filename.lower().rsplit(".", 1)[-1] if "." in filename else ""
    if ext == "pdf":
        import fitz

        pages: list[str] = []
        with fitz.open(stream=data, filetype="pdf") as document:
            for page_number, page in enumerate(document, start=1):
                text = page.get_text("text").strip()
                if text:
                    pages.append(f"[Page {page_number}]\n{text}")
        extracted = "\n\n".join(pages)
        if not extracted:
            raise ValueError(
                "No selectable text was found. This may be a scanned PDF; image OCR is not included in this version."
            )
        return extracted

    if ext == "txt":
        return data.decode("utf-8", errors="replace")

    if ext == "docx":
        from docx import Document

        document = Document(io.BytesIO(data))
        paragraphs = [paragraph.text for paragraph in document.paragraphs if paragraph.text.strip()]
        return "\n".join(paragraphs)

    if ext == "pptx":
        from pptx import Presentation

        presentation = Presentation(io.BytesIO(data))
        slides: list[str] = []
        for slide_number, slide in enumerate(presentation.slides, start=1):
            lines = [shape.text.strip() for shape in slide.shapes if getattr(shape, "has_text_frame", False) and shape.text.strip()]
            if lines:
                slides.append(f"[Slide {slide_number}]\n" + "\n".join(lines))
        return "\n\n".join(slides)

    raise ValueError("Unsupported file type. Upload PDF, TXT, DOCX, or PPTX files.")


def chunk_text(
    text: str,
    source: str,
    course: str,
    chunk_size: int = 1100,
    overlap: int = 160,
) -> list[dict[str, Any]]:
    """Split extracted text into overlapping chunks with source metadata."""
    if chunk_size < 200:
        raise ValueError("chunk_size must be at least 200 characters.")
    if overlap < 0 or overlap >= chunk_size:
        raise ValueError("overlap must be non-negative and smaller than chunk_size.")

    normalised = re.sub(r"[ \t]+", " ", text.replace("\r", "\n"))
    normalised = re.sub(r"\n{3,}", "\n\n", normalised).strip()
    if not normalised:
        return []

    chunks: list[dict[str, Any]] = []
    start = 0
    while start < len(normalised):
        end = min(start + chunk_size, len(normalised))
        if end < len(normalised):
            boundary = max(
                normalised.rfind(". ", start, end),
                normalised.rfind("\n", start, end),
                normalised.rfind("; ", start, end),
            )
            if boundary > start + chunk_size // 2:
                end = boundary + 1

        content = normalised[start:end].strip()
        if content:
            page_match = re.search(r"\[Page\s+(\d+)\]", content, flags=re.IGNORECASE)
            slide_match = re.search(r"\[Slide\s+(\d+)\]", content, flags=re.IGNORECASE)
            metadata: dict[str, Any] = {"course": course, "start": start, "end": end}
            if page_match:
                metadata["page"] = int(page_match.group(1))
            if slide_match:
                metadata["slide"] = int(slide_match.group(1))
            chunks.append({"text": content, "source": source, "metadata": metadata})

        if end >= len(normalised):
            break
        start = max(end - overlap, start + 1)

    return chunks
