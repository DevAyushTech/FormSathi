import re
from io import BytesIO
from pathlib import PureWindowsPath

import pymupdf
from PIL import Image

from app.config import Settings
from app.core.document_errors import (
    DocumentTooLarge,
    InvalidDocument,
    UnsupportedDocument,
)

FORMATS = {
    "pdf": ("application/pdf", b"%PDF-"),
    "png": ("image/png", b"\x89PNG\r\n\x1a\n"),
    "jpeg": ("image/jpeg", b"\xff\xd8\xff"),
}

# Native parser diagnostics may include input strings.
pymupdf.TOOLS.mupdf_display_errors(False)
pymupdf.TOOLS.mupdf_display_warnings(False)


def validate(
    data: bytes, filename: str, mime: str | None, config: Settings
) -> tuple[str, str, int]:
    if not data:
        raise InvalidDocument()
    if len(data) > config.max_upload_size_bytes:
        raise DocumentTooLarge()
    path = PureWindowsPath(filename)
    ext = path.suffix.lower()[1:]
    if ext not in config.allowed_file_types:
        raise UnsupportedDocument()
    kind = "jpeg" if ext == "jpg" else ext
    expected, signature = FORMATS[kind]
    if mime and mime.partition(";")[0].strip().lower() not in {
        expected,
        "application/octet-stream",
    }:
        raise UnsupportedDocument()
    if not data.startswith(signature):
        raise UnsupportedDocument()
    stem = re.sub(r"[^\w -]", "_", path.stem).strip()[:120] or "document"
    count = 1
    try:
        if kind == "pdf":
            with pymupdf.open(stream=data, filetype="pdf") as pdf:
                if (
                    not pdf.is_pdf
                    or pdf.is_repaired
                    or pdf.needs_pass
                    or not pdf.page_count
                    or not data.rstrip().endswith(b"%%EOF")
                ):
                    raise InvalidDocument()
                count = pdf.page_count
                if count > config.pdf_max_pages:
                    raise DocumentTooLarge()
        else:
            with Image.open(BytesIO(data)) as image:
                if image.width * image.height > config.max_image_pixels:
                    raise DocumentTooLarge()
                if image.format.lower() != kind or getattr(image, "n_frames", 1) != 1:
                    raise InvalidDocument()
                image.verify()
            with Image.open(BytesIO(data)) as image:
                image.load()
    except (DocumentTooLarge, InvalidDocument):
        raise
    except Image.DecompressionBombError as exc:
        raise DocumentTooLarge() from exc
    except Exception as exc:
        raise InvalidDocument() from exc
    return f"{stem}.{ext}", kind, count
