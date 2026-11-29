# FormSaathi

FormSaathi is a government benefits and application navigator. Phase 3 extracts cited scheme information from the pages stored by Phase 2. The health endpoint checks that the API is serving requests; it does not probe OCR, storage or AI.

## Run locally (Windows PowerShell)

Prerequisites: Python 3.12 with the Windows Python launcher, PowerShell, and internet access to install packages. No AWS credentials or other service accounts are needed.

From the repository root:

```powershell
cd backend
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements-dev.txt
Copy-Item .env.example .env
uvicorn app.main:app --reload
```

The development requirements include runtime requirements. For runtime only, install `-r requirements.txt` instead. If activation is restricted, use `.\.venv\Scripts\python.exe -m pip` and `.\.venv\Scripts\python.exe -m uvicorn` directly. Stop the server with Ctrl+C.

| URL | Purpose |
| --- | --- |
| http://127.0.0.1:8000/ | Welcome message and version |
| http://127.0.0.1:8000/api/v1/health | Application name, version and health |
| http://127.0.0.1:8000/docs | Swagger UI |
| http://127.0.0.1:8000/redoc | ReDoc |
| http://127.0.0.1:8000/openapi.json | OpenAPI schema |

The interactive documentation loads browser assets from a public CDN. API requests and tests work offline once dependencies are installed.

## Architecture and configuration

`main.py` composes the root and versioned routers, CORS policy, exception handlers and application lifespan. Endpoints return typed Pydantic responses. Errors return `code` and `message`; unexpected exceptions do not return a traceback. Lifecycle and error logs contain timestamps and severity; the app suppresses raw access lines to avoid recording query data.

`app.config.settings` validates process environment variables at import time, falling back to `backend/.env` and then defaults. See `.env.example` for all keys. `CORS_ORIGINS` takes a JSON list of HTTP(S) origins, e.g. `["http://localhost:3000"]`; the default list is empty. `DEBUG` enables additional diagnostics at `LOG_LEVEL=DEBUG`, never traceback responses. `AWS_REGION` is reserved. Restart after changing settings.

```text
backend/
  app/
    main.py, config.py, logging_config.py
    api/root.py                 # unversioned welcome route
    api/v1/router.py            # versioned route composition
    api/v1/endpoints/health.py
    core/exceptions.py, core/security.py
    schemas/common.py
    api/v1/endpoints/documents.py, schemas/documents.py, core/document_errors.py
    services/documents.py, services/extraction.py, services/ocr.py
    repositories/documents.py, utils/document_validation.py
  tests/test_health.py, tests/test_documents.py
  requirements.txt, requirements-dev.txt, pyproject.toml
  .env.example, .gitignore
docs/architecture/
scripts/
README.md, .gitignore
```

## Checks (PowerShell)

The full suite includes document intelligence API, evidence validation, error handling and persistence tests using an in-memory HTTP provider double. No provider account or network is needed.

From `backend` with the virtual environment active:

```powershell
pytest
ruff check .
ruff format .
ruff format --check .
```

From the repository root, run `powershell -NoProfile -File .\scripts\verify-backend.ps1` to start an isolated verification server on port 18731 with AWS credentials disabled, check both JSON endpoints, and open Swagger UI and ReDoc in headless Chrome or Edge. This check expects the sample settings, a free port and CDN access.

## Upload and read a document

With the backend running, use another PowerShell window. Replace `C:/Documents/scheme.pdf` with a local PDF, JPG, JPEG or PNG:

```powershell
$base = 'http://127.0.0.1:8000/api/v1/documents'
$doc = curl.exe --fail -F 'file=@C:/Documents/scheme.pdf;type=application/pdf' "$base/upload" | ConvertFrom-Json
$url = "$base/$($doc.document_id)"
Invoke-RestMethod $url                    # metadata and status
(Invoke-RestMethod "$url/content").pages  # ordered text, method and warnings
Invoke-RestMethod -Method Delete $url      # delete original and extracted content
```

`POST /upload` processes the multipart `file` synchronously and returns **201** with metadata for the created document. Check `processing_status` and `warnings` even after a 201. `GET /{id}` returns metadata; `GET /{id}/content` returns `{metadata, pages}` without the binary. `DELETE /{id}` returns **204**. Unknown IDs return 404. Upload errors include 413 (limit), 415 (unsupported or inconsistent format), and 422 (empty or invalid document).

The service validates extension, supplied MIME, signatures, and parseability before writing UUID-named originals. Image validation checks dimensions, verifies the file and decodes pixels. Encrypted and repaired PDFs and multi-frame images are rejected. PyMuPDF extracts sorted text per PDF page. Pages below `PDF_TEXT_MIN_CHARS` alphanumeric characters are rendered for OCR only when the provider is available. Images use one OCR page. Results retain 1-based page numbers. `requires_ocr` indicates the page triggered fallback; `extraction_method` tells which source actually supplied its text. If OCR fails or finds nothing, any embedded text is retained. `completed` with warnings can mean partial success; `failed` means no text was recovered. A blank page is retained with a warning.

### Local storage and settings

Under `DOCUMENT_STORAGE_DIR` (default `backend/.documents` when started as documented), `originals/` holds binaries and `records/` holds atomically replaced JSON containing metadata and text. Neither directory is served by a static route. The original name is sanitized and kept only in metadata. Deletion removes both files. Use a private directory writable only by the backend account, with appropriate Windows ACLs; custom storage outside the default directory must also be kept out of version control.

Defaults: `MAX_UPLOAD_SIZE_BYTES=10485760`, `PDF_MAX_PAGES=100`, `MAX_IMAGE_PIXELS=20000000`, `PDF_TEXT_MIN_CHARS=24`, `OCR_DPI=180`, `OCR_TIMEOUT_SECONDS=30` per page. `ALLOWED_FILE_TYPES` is a JSON array that can narrow the supported extensions. The multipart request also has a 64 KiB allowance above the file limit for framing. For an existing Phase 1 `.env`, copy only settings you want to override from `.env.example`.

### Optional Tesseract setup on Windows

Embedded PDF text works without an OCR installation. For scans and photos, install Tesseract 5 (for example, `winget install --id UB-Mannheim.TesseractOCR --exact`) and the trained language data required by your documents. Verify the actual install path and languages in PowerShell:

```powershell
& 'C:\Program Files\Tesseract-OCR\tesseract.exe' --version
& 'C:\Program Files\Tesseract-OCR\tesseract.exe' --list-langs
```

In `backend/.env`, set `TESSERACT_EXECUTABLE="C:/Program Files/Tesseract-OCR/tesseract.exe"` if it is not on PATH. Set `OCR_LANGUAGE=eng` or, with both models installed, `OCR_LANGUAGE=eng+hin`. Restart the backend. `OCR_ENABLED=false` disables fallback. Missing executables, unavailable language data, timeouts and unrecognized pages produce warnings without suppressing successful pages. Tests use generated documents and an OCR double; they do not require Tesseract.

### Development limits

Run locally with a single worker. Ingestion is serialized because the PDF parser is not thread-safe; large scanned PDFs can take several per-page OCR timeouts. The threshold measures text length, not semantic quality; a page with enough selectable text may still have unrecognized image regions. Reading order for columns and tables is approximate. Originals and JSON are unencrypted; there is no authentication, per-user authorization, background retry, or crash recovery for interrupted processing. Keep the API on loopback. S3, Textract and database persistence are future replacements for the storage, OCR and repository interfaces.

## Phase 3: Analyze an uploaded scheme document

Analysis is opt-in per document. Running it sends the stored readable page text, page numbers and document UUID to your configured provider. Choose a provider permitted to receive that material. Upload alone does not trigger AI.

In your private `backend/.env` or process environment, configure the following and restart Uvicorn. Do not commit `.env` or put credentials in `AI_BASE_URL`, model names, or sample files.

| Setting | Meaning / default |
|---|---|
| `AI_PROVIDER` | `none` by default; set `openai_compatible` to enable analysis |
| `AI_MODEL` | Model identifier from your provider; required |
| `AI_API_KEY` | Bearer credential; set privately, never in `.env.example` |
| `AI_BASE_URL` | Trusted API prefix, default `https://api.openai.com/v1`; the adapter appends `/chat/completions`. HTTPS except loopback. |
| `AI_TIMEOUT_SECONDS` | HTTP write/pool phase timeout, default 45 seconds; not a total request deadline |
| `AI_MAX_RETRIES` | Additional transient-error attempts (0–3, default 1) |
| `AI_CONNECT_TIMEOUT_SECONDS` | Connection timeout, default 10 seconds |
| `AI_RESPONSE_TIMEOUT_SECONDS` | Response/read inactivity timeout, default 180 seconds |
| `AI_CONCURRENT_REQUESTS` | Maximum simultaneous provider requests, default 1 |
| `AI_MAX_OUTPUT_TOKENS` | Maximum generated tokens per chunk, default 8192 |
| `AI_REASONING_EFFORT` | Optional OpenAI-compatible reasoning hint (`low`, `medium`, `high`); use `low` for Gemini Flash |
| `AI_TEMPERATURE` | Optional; omit the setting if unsupported |
| `AI_MAX_INPUT_CHARS` | Total readable document character limit, default 1000000. Existing explicit `.env` overrides still apply. |
| `AI_CHUNK_CHARS` | Maximum characters in each serialized user message including page metadata and escaping (default 6000, minimum 256). The fixed system instructions and generated answer are additional. |

The adapter requests Chat Completions JSON object mode by default. Set `AI_JSON_MODE=false` only for endpoints requiring prompt-only JSON. Both modes accept plain JSON or one whole JSON code fence and apply identical validation. The server binds the document UUID from the request; an explicitly wrong ID is rejected. On failure, check `formsaathi.analysis` warnings in the server terminal for the chunk, reason, schema field path and safe response metadata. No raw quotes, unknown JSON keys, provider messages or authorization headers are logged. Whitespace and punctuation comparisons are diagnostic only.

The service reads the Phase 2 pages, packs whole pages into bounded requests and splits oversized pages without losing their page numbers. It validates each fact against the submitted segment and original page. Invalid output invalidates that chunk. Repeated facts retain distinct citations. Financial benefits appear in `application.disbursement`; null on partial results means not found in successfully analyzed chunks. Quote matching establishes provenance, not semantic correctness or completeness.

```powershell
$id = Read-Host 'Document UUID from the upload response'
$url = "http://127.0.0.1:8000/api/v1/documents/$id"
$analysis = Invoke-RestMethod -Method Post "$url/analyze"
$analysis.result.identification.scheme_name | ConvertTo-Json -Depth 8
Invoke-RestMethod "$url/analysis" | ConvertTo-Json -Depth 12
```

`POST /api/v1/documents/{id}/analyze` is synchronous and creates or replaces the latest attempt. `GET /api/v1/documents/{id}/analysis` returns its status, timestamps, provider/model, warnings, error and result. Before the first attempt GET returns 404; while a run is active it can return `processing`. Each attempt is atomically persisted in `DOCUMENT_STORAGE_DIR/analyses`; deleting the parent document also deletes this file. A failed reanalysis replaces the previous result. After an interrupted run, POST again.

Example `result.application` fragment (illustrative source on page 2):

```json
{"method":[{"value":"online","status":"explicit","evidence":{"source_document_id":"5ec9d71e-f194-47d5-a9f0-827b36e4f807","page_number":2,"text":"Apply online.","confidence":0.93,"verification_required":false}}],"deadline":null}
```

Use GET during the POST to inspect `current_chunk`, `total_chunks`, `completed_chunks`, `failed_chunks` (1-based indexes), and warnings. A timeout or invalid answer affects that chunk; later chunks can succeed. Exhausted rate limits and missing configuration stop further requests. HTTP 200 with `status: partial` means some facts were recovered but coverage is incomplete. If no chunks succeeded, POST returns a safe HTTP error; GET retains the details. Requests are sequential, and rerunning the POST starts from scratch. Keep one POST outstanding and poll with GET. Typical errors: `409` unready/empty source, `413` document exceeds the whole-document limit, `429` rate limit, `502` invalid output/provider failure, `503` missing configuration, `504` timeout. Character budgets are not token limits: reduce `AI_CHUNK_CHARS` for slower models or smaller context windows.
