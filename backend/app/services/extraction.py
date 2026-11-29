from collections.abc import Callable, Iterator
from io import BytesIO
from math import ceil

import pymupdf
from PIL import Image, ImageOps

from app.config import Settings
from app.schemas.documents import PageResult
from app.services.ocr import OCRProvider


def apply_ocr(
    result: PageResult, provider: OCRProvider, render: Callable[[], Image.Image]
) -> None:
    result.requires_ocr = True
    try:
        reason = provider.unavailable_reason()
        if reason:
            result.warnings.append(reason)
            return
        with render() as image:
            text = provider.recognize(image)
        if text.strip():
            result.extraction_method = "ocr"
            result.extracted_text = text
        else:
            result.warnings.append("OCR returned no readable text.")
    except Exception:
        result.warnings.append("OCR failed; check engine, language data and timeout.")


def render_page(page: pymupdf.Page, config: Settings) -> Image.Image:
    scale = config.ocr_dpi / 72
    if (
        ceil(page.rect.width * scale) * ceil(page.rect.height * scale)
        > config.max_image_pixels
    ):
        raise ValueError("Rendering exceeds pixel budget")
    pix = page.get_pixmap(dpi=config.ocr_dpi, colorspace=pymupdf.csRGB, alpha=False)
    return Image.frombytes("RGB", (pix.width, pix.height), pix.samples)


def extract(
    data: bytes, kind: str, config: Settings, provider: OCRProvider
) -> Iterator[PageResult]:
    if kind != "pdf":
        with Image.open(BytesIO(data)) as image:
            result = PageResult(
                page_number=1, width_px=image.width, height_px=image.height
            )
            apply_ocr(
                result, provider, lambda: ImageOps.exif_transpose(image).convert("RGB")
            )
            yield result
        return
    with pymupdf.open(stream=data, filetype="pdf") as pdf:
        for index in range(pdf.page_count):
            result = PageResult(page_number=index + 1)
            try:
                page = pdf[index]
                try:
                    text = page.get_text("text", sort=True)
                    if text.strip():
                        result.extracted_text = text
                        result.extraction_method = "pdf_text"
                except Exception:
                    result.warnings.append("Embedded text extraction failed.")
                if (
                    sum(c.isalnum() for c in result.extracted_text)
                    < config.pdf_text_min_chars
                ):
                    apply_ocr(result, provider, lambda p=page: render_page(p, config))
            except Exception:
                result.warnings.append("PDF page could not be read.")
            yield result
