from io import BytesIO
from uuid import UUID, uuid4

import pymupdf
import pytest
from fastapi.testclient import TestClient
from PIL import Image

from app.config import Settings
from app.main import app
from app.repositories.documents import JsonRepository, LocalFiles
from app.services.documents import DocumentService, document_service
from app.services.ocr import LocalOCR

BASE = "/api/v1/documents"
TEXT = "This scheme supports eligible rural households."


def image(fmt="PNG"):
    buffer = BytesIO()
    Image.new("RGB", (100, 40), "white").save(buffer, fmt)
    return buffer.getvalue()


def pdf(*pages):
    with pymupdf.open() as doc:
        for text in pages:
            page = doc.new_page(width=300, height=200)
            if text is None:
                page.insert_image(page.rect, stream=image())
            elif text:
                page.insert_text((10, 30), text)
        return doc.tobytes(deflate=True)


class StubOCR:
    calls = 0
    broken = False

    def unavailable_reason(self):
        return None

    def recognize(self, img):
        self.calls += 1
        assert img.width > 0
        if self.broken:
            raise RuntimeError("private diagnostic")
        return "Recognized line"


@pytest.fixture
def api(tmp_path):
    config = Settings(
        _env_file=None, document_storage_dir=tmp_path, max_upload_size_bytes=16384
    )
    service = DocumentService(
        config,
        LocalFiles(tmp_path / "originals"),
        JsonRepository(tmp_path / "records"),
        StubOCR(),
    )
    app.dependency_overrides[document_service] = lambda: service
    try:
        with TestClient(app) as client:
            yield client, service
    finally:
        del app.dependency_overrides[document_service]


def post(api, data, name="scheme.pdf", mime="application/pdf"):
    return api[0].post(BASE + "/upload", files={"file": (name, data, mime)})


def test_pdf_lifecycle(api, tmp_path):
    data = pdf(TEXT, TEXT + " Page two")
    response = post(api, data, "../../scheme.pdf")
    assert response.status_code == 201
    meta = response.json()
    key = UUID(meta["document_id"])
    assert key.version == 4
    assert meta["original_filename"] == "scheme.pdf"
    assert meta["processing_status"] == "completed" and meta["page_count"] == 2
    assert meta["file_size"] == len(data) and meta["warnings"] == []
    client, service = api
    assert service.storage.exists(key) and service.storage.retrieve(key) == data
    assert JsonRepository(tmp_path / "records").get(key).metadata.document_id == key
    url = f"{BASE}/{key}"
    assert client.get(url).json() == meta
    pages = client.get(url + "/content").json()["pages"]
    assert [(p["page_number"], p["extracted_text"].strip()) for p in pages] == [
        (1, TEXT),
        (2, TEXT + " Page two"),
    ]
    assert service.ocr.calls == 0
    assert client.delete(url).status_code == 204
    assert not service.storage.exists(key) and not list(
        (tmp_path / "records").iterdir()
    )
    assert client.get(url + "/content").status_code == 404


@pytest.mark.parametrize(
    ("ext", "fmt"), [("jpg", "JPEG"), ("jpeg", "JPEG"), ("png", "PNG")]
)
def test_image(api, ext, fmt):
    res = post(api, image(fmt), "file." + ext, "image/" + fmt.lower())
    assert res.status_code == 201
    m = res.json()
    assert m["extraction_method"] == "ocr" and m["page_count"] == 1
    page = api[0].get(f"{BASE}/{m['document_id']}/content").json()["pages"][0]
    assert (
        page["page_number"],
        page["width_px"],
        page["height_px"],
        page["extracted_text"],
    ) == (1, 100, 40, "Recognized line")


@pytest.mark.parametrize("broken", [False, True])
def test_mixed_pdf(api, broken):
    api[1].ocr.broken = broken
    m = post(api, pdf(TEXT, None, TEXT)).json()
    pages = api[0].get(f"{BASE}/{m['document_id']}/content").json()["pages"]
    assert m["processing_status"] == "completed" and bool(m["warnings"]) == broken
    assert api[1].ocr.calls == 1 and pages[1]["requires_ocr"]
    assert [p["extraction_method"] for p in pages] == [
        "pdf_text",
        "none" if broken else "ocr",
        "pdf_text",
    ]
    assert [p["page_number"] for p in pages] == [1, 2, 3]
    assert pages[2]["extracted_text"].strip() == TEXT
    assert "private diagnostic" not in str(pages)


def test_missing_tesseract_and_short_embedded_text(api):
    api[1].config.tesseract_executable = "formsaathi-nonexistent-engine"
    api[1].ocr = LocalOCR(api[1].config)
    failed = post(api, pdf(None, "")).json()
    assert failed["processing_status"] == "failed" and failed["error"]
    assert all("Install Tesseract" in w for w in failed["warnings"])
    short = post(api, pdf("Title")).json()
    assert short["processing_status"] == "completed" and short["warnings"]
    page = api[0].get(f"{BASE}/{short['document_id']}/content").json()["pages"][0]
    assert page["extracted_text"].strip() == "Title"


@pytest.mark.parametrize(
    ("data", "name", "mime", "status"),
    [
        (b"", "x.pdf", "application/pdf", 422),
        (b"abc", "x.txt", "text/plain", 415),
        (b"abc", "x.pdf", "application/pdf", 415),
        (b"%PDF-123", "x.pdf", "image/png", 415),
        (b"%PDF-invalid", "x.pdf", "application/pdf", 422),
        (b"\x89PNG\r\n\x1a\ninvalid", "x.png", "image/png", 422),
        (b"x" * 16385, "x.pdf", "application/pdf", 413),
    ],
)
def test_invalid_inputs(api, tmp_path, data, name, mime, status):
    assert post(api, data, name, mime).status_code == status
    assert not list(tmp_path.iterdir())


def test_page_and_pixel_limits(api):
    api[1].config.pdf_max_pages = 1
    api[1].config.max_image_pixels = 100
    assert post(api, pdf(TEXT, TEXT)).status_code == 413
    assert post(api, image(), "x.png", "image/png").status_code == 413


def test_unknown_and_unsafe_ids(api):
    url = f"{BASE}/{uuid4()}"
    assert api[0].get(url).status_code == api[0].delete(url).status_code == 404
    assert api[0].get(BASE + "/not-a-uuid").status_code == 422
    with pytest.raises(ValueError):
        api[1].storage.save("../escape", b"data")


def test_multipart_wire_limit(api, monkeypatch):
    from app.config import settings

    monkeypatch.setattr(settings, "max_upload_size_bytes", 1024)
    res = api[0].post(
        BASE + "/upload",
        files={
            "ignored": ("other.bin", bytes(70000)),
            "file": ("x.pdf", pdf(TEXT), "application/pdf"),
        },
    )
    assert res.status_code == 413


def test_local_ocr_command(monkeypatch):
    from subprocess import CompletedProcess

    config = Settings(
        _env_file=None,
        ocr_enabled=True,
        tesseract_executable="tesseract",
        ocr_language="hin",
        ocr_timeout_seconds=5,
    )
    provider = LocalOCR(config)
    monkeypatch.setattr("app.services.ocr.shutil.which", lambda name: name)

    def run(args, **kwargs):
        assert args == ["tesseract", "stdin", "stdout", "-l", "hin"]
        assert kwargs["timeout"] == 5 and kwargs["input"].startswith(b"\x89PNG")
        return CompletedProcess(args, 0, "पात्रता\n".encode())

    monkeypatch.setattr("app.services.ocr.subprocess.run", run)
    assert provider.unavailable_reason() is None
    assert provider.recognize(Image.new("RGB", (4, 4))) == "पात्रता"
