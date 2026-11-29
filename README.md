<div align="center">

# FormSathi 🇮🇳
### Government Benefits, Made Understandable.

**A citizen-first navigator that turns confusing government scheme documents into clear, evidence-backed guidance.**

<p>
  <a href="https://form-sathi-eta.vercel.app/"><strong>🌐 Live Web App</strong></a> ·
  <a href="https://formsathi-api.onrender.com/"><strong>⚙️ Live API</strong></a> ·
  <a href="https://formsathi-api.onrender.com/docs"><strong>📚 API Docs</strong></a> ·
  <a href="https://github.com/sonalisharmas2006-oss/FormSathi"><strong>💻 Source Code</strong></a>
</p>

![Frontend](https://img.shields.io/badge/Frontend-Vercel-black?logo=vercel)
![Backend](https://img.shields.io/badge/API-Render-46E3B7?logo=render)
![Python](https://img.shields.io/badge/Python-3.12+-3776AB?logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-API-009688?logo=fastapi)
![Status](https://img.shields.io/badge/Project-Prototype%20%7C%20Hackathon-orange)

</div>

---

## ✨ The problem

Government benefits and welfare schemes can be life-changing—but their information is often buried in long PDFs, complex language, eligibility conditions, forms, deadlines and scattered instructions.

**FormSathi is designed to make that information easier to understand and act on.**

It helps users move from a document full of bureaucracy to a structured view of:
- 🧭 **Scheme identification** — understand what a document or scheme is about.
- 👤 **Eligibility clues** — surface requirements and conditions stated in the source.
- 💰 **Benefits** — identify financial and non-financial assistance described in the document.
- 📝 **Application guidance** — extract application methods, required information and deadlines when available.
- 🔎 **Evidence-first answers** — keep extracted facts linked to the source page and supporting text.
- 📄 **Document intelligence** — upload PDF and image documents and extract readable content.
- 🤖 **AI conversational assistant** — chat through a citizen-safe, configurable AI endpoint.\n- 🤖 **AI-assisted document analysis** — opt-in analysis of extracted text using a configured compatible AI provider.

> **Principle:** AI should explain the source—not invent government rules. Evidence and uncertainty stay visible.

---

## 🏗️ System architecture

The architecture below reflects the current codebase and deployment topology. The frontend and API are deployed separately; document processing and analysis are handled by the FastAPI backend.

```mermaid
flowchart TD
    Citizen["👤 Citizen / User"] --> Web["FormSathi Web App"]
    Web -->|HTTPS| Vercel["Vercel · Frontend Hosting"]
    Vercel --> UI["Responsive UI · Multi-page Vite App"]
    UI --> Router["Client-side Router"]
    Router --> Pages["Home · Benefits · About · Safety · Chat"]
    UI -->|REST / JSON| Render["Render · FastAPI Service"]
    
    subgraph API["Backend · FastAPI"]
      Render --> Root["Root & Health Endpoints"]
      Render --> V1["API v1 Router"]
      V1 --> Documents["Document API"]
      Documents --> Validation["File Validation & Limits"]
      Validation --> Extraction["Document Extraction Service"]
      Extraction --> PDF["PDF Text Extraction"]
      Extraction --> OCR["OCR Fallback · Tesseract"]
      Extraction --> Repository["Document Repository"]
      Repository --> Storage["Local File + JSON Storage"]
      Documents --> Analysis["Opt-in Analysis Endpoint"]
      Analysis --> Chunking["Page-aware Chunking"]
      Chunking --> AIAdapter["AI Provider Adapter"]
      AIAdapter --> Provider["Compatible AI Provider"]
      Analysis --> Evidence["Evidence & Schema Validation"]
    end

    UI -->|Upload · Retrieve · Analyze · JWT| Documents
    UI -->|Health / API calls| Root
    Evidence --> Response["Structured Results + Citations + Warnings"]
    Response --> UI
    Config["Environment Configuration"] -.-> API
    Supabase["Supabase Configuration · Integration Not Yet Wired"] -.-> Config
```

### Request lifecycle

```mermaid
sequenceDiagram
    actor User
    participant UI as FormSathi Frontend
    participant API as FastAPI
    participant Extract as Extraction Pipeline
    participant Repo as Document Repository
    participant AI as AI Provider

    User->>UI: Upload PDF / image
    UI->>API: POST /api/v1/documents/upload
    API->>API: Validate type, signature, size & content
    API->>Extract: Extract page text
    Extract->>Extract: PDF text → OCR fallback when needed
    Extract->>Repo: Persist original + metadata + page text
    Repo-->>API: Document metadata
    API-->>UI: Document ID + processing status

    User->>UI: Request analysis
    UI->>API: POST /documents/{id}/analyze
    API->>Repo: Load extracted pages
    Repo-->>API: Page text + source metadata
    API->>AI: Bounded, page-aware chunks (opt-in)
    AI-->>API: Structured candidate facts
    API->>API: Validate schema + evidence against source
    API-->>UI: Facts, citations, warnings & analysis status
```

---

## 🚀 Live deployment

| Layer | Platform | URL |
|---|---|---|
| Web application | **Vercel** | [form-sathi-eta.vercel.app](https://form-sathi-eta.vercel.app/) |
| Backend API | **Render** | [formsathi-api.onrender.com](https://formsathi-api.onrender.com/) |
| API health | FastAPI | [Health endpoint](https://formsathi-api.onrender.com/api/v1/health) |
| Conversational endpoint | POST `/api/v1/chat` | Citizen-safe AI chat |\n| Interactive API docs | Swagger UI | [OpenAPI docs](https://formsathi-api.onrender.com/docs) |
| Alternative API docs | ReDoc | [ReDoc](https://formsathi-api.onrender.com/redoc) |

---

## 🧠 How it works

### 1 · Upload
A user uploads a supported document: PDF, JPG, JPEG or PNG. The service validates its extension, MIME type, file signature, size, dimensions and readability before accepting it.

### 2 · Extract
- PDFs: extract selectable text page-by-page.
- Low-text PDF pages: attempt OCR fallback when configured and available.
- Images: OCR extracts a text page.
- Page numbers and extraction methods are retained.

### 3 · Analyze (explicitly requested)
The user can request analysis of an uploaded document. Readable text is divided into bounded, page-aware chunks and sent to the configured AI provider.

### 4 · Validate & return
Structured results are checked against the response schema and source text. Evidence records preserve source document ID, page number, quoted text and verification metadata. Partial results and warnings are represented rather than silently treated as complete.

---

## 🛠️ Technology

| Area | Stack |
|---|---|
| Frontend | Vite · JavaScript · HTML · CSS |
| API | Python · FastAPI · Pydantic |
| API design | REST · OpenAPI · Swagger · ReDoc |
| Document processing | PyMuPDF · image validation · OCR pipeline |
| OCR | Tesseract (optional/configurable) |
| AI | Configurable OpenAI-compatible provider adapter |
| Persistence (current) | Local originals + JSON records |
| Deployment | Vercel (frontend) · Render (API) |
| Testing & quality | Pytest · Ruff |

---

## 📁 Repository map

```text
FormSathi/
├── frontend/
│   ├── *.html
│   ├── src/
│   │   ├── components/
│   │   ├── pages/
│   │   ├── router.js
│   │   └── style.css
│   └── vercel.json
├── backend/
│   ├── app/
│   │   ├── api/
│   │   │   └── v1/
│   │   │       └── endpoints/
│   │   ├── core/
│   │   ├── repositories/
│   │   ├── schemas/
│   │   ├── services/
│   │   └── utils/
│   ├── tests/
│   ├── requirements.txt
│   └── .env.example
├── docs/
│   └── architecture/
├── scripts/
└── README.md
```

---

## ⚡ Run locally

### Prerequisites
- Python 3.12
- Windows PowerShell (commands below) or a compatible shell
- Internet access to install dependencies
- Optional: Tesseract OCR for scanned documents

### Backend

```powershell
cd backend
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements-dev.txt
Copy-Item .env.example .env
uvicorn app.main:app --reload
```

The API runs at `http://127.0.0.1:8000`.

| Endpoint | Purpose |
|---|---|
| `/` | API welcome |
| `/api/v1/health` | Health status |
| `/docs` | Interactive Swagger docs |
| `/redoc` | ReDoc |
| `/openapi.json` | OpenAPI schema |

### Frontend

From a second terminal:

```powershell
cd frontend
npm install
npm run dev
```

Use the local URL printed by Vite.

---

## 🔌 Integration configuration\n\nThe frontend uses the public Supabase anon/publishable key for sign-in; the backend uses the same public key to validate sessions and access user-scoped rows. Do not place a service-role key in either application. Apply every SQL migration under `supabase/migrations/` before enabling authenticated document workflows. Configure the frontend Vite variables and backend Supabase variables in the respective hosting environments.\n\n## 🧪 Quality checks\n\nGitHub Actions runs backend tests/lint and the Vite production build on pushes and pull requests.

From the backend directory:

```powershell
pytest
ruff check .
ruff format --check .
```

The test suite uses generated documents and provider doubles; it does not require a live AI account for normal tests.

---

## 🔐 Privacy, safety & current limitations

FormSathi is a prototype and **not an official government service**.

- Analysis is opt-in; uploading a document does not automatically call an AI provider.
- Choose an AI provider appropriate for the sensitivity of the submitted document.
- Extracted evidence establishes traceability, not guaranteed semantic correctness.
- Original documents and extracted payloads are stored in a private Supabase bucket and RLS-protected tables. Authenticated chat sessions and analysis records are stored in Supabase.
- Supabase Auth is used for document workflows; document ownership is enforced through RLS-scoped requests. The Supabase SQL migrations must be applied to the deployed project before those workflows work.\n- Original uploads are stored in a private Supabase Storage bucket; extracted page payloads and analysis records are stored in Supabase.\n- Analysis execution still uses local temporary working files on the API instance; this is only a processing cache, not the system of record.\n- Encryption-at-rest is delegated to the hosting/storage provider; background processing and recovery are not yet implemented.
- The API's local processing cache is ephemeral; durable originals and extracted payloads are stored in Supabase. Avoid uploading highly sensitive documents until the product's security review is complete.
- Scheme eligibility and application decisions must be confirmed with the official government source or department.

**Never commit secrets.** Keep API keys and private environment values in deployment settings or a local `.env` file excluded from Git.

---

## 🗺️ Roadmap

- [x] Supabase authentication and per-user document ownership\n- [x] Private Supabase document storage and RLS\n- [x] Persist document analyses and authenticated chat history\n- [x] Official government source portal catalog and retrieval
- [ ] Persistent object storage and database-backed metadata
- [ ] Production-grade encrypted document storage
- [ ] Background processing, retry and recovery
- [ ] Official scheme source discovery and freshness tracking
- [ ] Multilingual extraction and citizen-friendly explanations
- [ ] Accessibility-first guided application journeys
- [ ] Explainable eligibility checklist with evidence
- [ ] Human review / official-source confirmation workflow

---

## 🤝 Built with a citizen-first mindset

FormSathi aims to reduce the distance between **a government document and a person who needs to understand it**.

If you are exploring the project, start with the live app, inspect the API docs, or dive into the architecture above.

<div align="center">

**Making public benefits easier to understand—one document at a time. 🇮🇳**

[Live App](https://form-sathi-eta.vercel.app/) · [API](https://formsathi-api.onrender.com/) · [API Docs](https://formsathi-api.onrender.com/docs)

</div>
