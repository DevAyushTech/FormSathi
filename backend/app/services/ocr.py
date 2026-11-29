import shutil
import subprocess
from io import BytesIO
from typing import Protocol

from PIL import Image

from app.config import Settings


class OCRProvider(Protocol):
    def unavailable_reason(self) -> str | None: ...
    def recognize(self, image: Image.Image) -> str: ...


class LocalOCR:
    def __init__(self, config: Settings):
        self.config = config

    def unavailable_reason(self) -> str | None:
        if not self.config.ocr_enabled:
            return "OCR is disabled; set OCR_ENABLED=true to enable it."
        if not shutil.which(self.config.tesseract_executable):
            return (
                "Install Tesseract and set TESSERACT_EXECUTABLE to its executable path."
            )
        return None

    def recognize(self, image: Image.Image) -> str:
        # No shell or user-controlled arguments; avoid temporary files and discard
        # engine diagnostics, which may contain sensitive document information.
        with BytesIO() as buffer:
            image.save(buffer, format="PNG")
            output = subprocess.run(
                [
                    self.config.tesseract_executable,
                    "stdin",
                    "stdout",
                    "-l",
                    self.config.ocr_language,
                ],
                input=buffer.getvalue(),
                stdout=subprocess.PIPE,
                stderr=subprocess.DEVNULL,
                check=True,
                timeout=self.config.ocr_timeout_seconds,
            )
        return output.stdout.decode("utf-8").strip()
