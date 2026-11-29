"""Plan complete-page requests where possible. Measure the serialized user message."""

import json
from uuid import UUID

from app.schemas.documents import PageResult

type Chunk = dict[int, str]


def source(key: UUID, chunk: Chunk) -> str:
    return json.dumps(
        {
            "document_id": str(key),
            "pages": [{"page_number": n, "text": text} for n, text in chunk.items()],
        },
        ensure_ascii=False,
        separators=(",", ":"),
    )


def plan(key: UUID, pages: dict[int, PageResult], limit: int) -> list[Chunk]:
    chunks: list[Chunk] = []
    current: Chunk = {}
    for n, page in sorted(pages.items()):
        text = page.extracted_text
        if len(text) <= limit and len(source(key, current | {n: text})) <= limit:
            current[n] = text
            continue
        if current:
            chunks.append(current)
            current = {}
        pos = 0
        while pos < len(text):
            # Binary search accounts for escaping and envelope overhead, even for
            # control-heavy OCR text. Never serialize an entire oversized page.
            lo, hi = 0, min(limit, len(text) - pos)
            while lo < hi:
                mid = (lo + hi + 1) // 2
                if len(source(key, {n: text[pos : pos + mid]})) <= limit:
                    lo = mid
                else:
                    hi = mid - 1
            if lo == 0:
                raise ValueError("Chunk budget cannot fit a source character")
            end = pos + lo
            if end < len(text):
                for separator in ("\n", ". ", "; ", " "):
                    boundary = text.rfind(separator, pos + lo // 2, end)
                    if boundary >= 0:
                        end = boundary + len(separator)
                        break
                chunks.append({n: text[pos:end]})
            else:
                current = {n: text[pos:end]}
            pos = end
    if current:
        chunks.append(current)
    return chunks
