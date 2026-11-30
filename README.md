<div align="center">

# FormSathi 🇮🇳
### Government Benefits, Made Understandable.

**A citizen-first navigator that turns confusing government scheme documents into clear, evidence-backed guidance.**

<p>
  <a href="https://form-sathi-khaki.vercel.app/"><strong>🌐 Live Web App (Vercel)</strong></a> ·
  <a href="https://formsathi-api.onrender.com/"><strong>⚙️ Live API</strong></a> ·
  <a href="https://formsathi-api.onrender.com/docs"><strong>📚 API Docs</strong></a> ·
  <a href="https://github.com/DevAyushTech/FormSathi"><strong>💻 Source Code</strong></a>
</p>

![Frontend](https://img.shields.io/badge/Frontend-Vercel-black?logo=vercel)
![Backend](https://img.shields.io/badge/API-Render-46E3B7?logo=render)
![Python](https://img.shields.io/badge/Python-3.12+-3776AB?logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-API-009688?logo=fastapi)
![Status](https://img.shields.io/badge/Project-Prototype%20%7C%20Hackathon-orange)

</div>

> **Prototype mode:** FormSathi currently does not require an account. Recent chats and analyzed document context are stored in the visitor's browser. Anonymous PDF uploads are processed in the Render instance's local document repository; this storage is temporary and may be cleared by a service restart/redeploy. Do not upload sensitive personal documents to this public demo. True cross-device private history requires a dedicated anonymous identity and durable storage layer.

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
- 🤖 **AI conversational assistant** — chat through a citizen-safe, configurable AI endpoint.
- 🤖 **AI-assisted document analysis** — opt-in analysis of extracted text using a configured compatible AI provider.

> **Principle:** AI should explain the source—not invent government rules. Evidence and uncertainty stay visible.

---

## 🏗️ System architecture

The architecture below reflects the current codebase and deployment topology. The Vercel frontend and Render API are deployed separately. The prototype uses browser-local anonymous chat history and instance-local anonymous document processing; it does not require Supabase Auth.

```mermaid
flowchart TD
    Citizen["👤 Citizen / User"] --> Web["FormSathi Web App"]
    Web -->|HTTPS| Netlify["Vercel · Frontend Hosting"]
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

    UI -->|Anonymous upload · Retrieve · Analyze| Documents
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

## 🏁 Techfest Campus to Cloud Hackathon

Hackathon documentation and demo preparation:
- [Idea Brief](docs/hackathon/IDEA_BRIEF.md)
- [Build Summary](docs/hackathon/BUILD_SUMMARY.md)
- [AWS Deployment Runbook](docs/hackathon/AWS_DEPLOYMENT.md)
- [3-minute Demo Script](docs/hackathon/DEMO_SCRIPT.md)

**AWS deployment status:** The currently verified public prototype links below are Vercel + Render. They are not an AWS deployment. The AWS runbook describes the deployment target; add an AWS-hosted URL here only after the deployment has been completed and smoke-tested. Do not submit a non-AWS URL as an AWS build.

## 🚀 Live deployment

| Layer | Platform | URL |
|---|---|---|
| Web application | **Vercel** | [form-sathi-khaki.vercel.app](https://form-sathi-khaki.vercel.app/) |
| Backend API | **Render** | [formsathi-api.onrender.com](https://formsathi-api.onrender.com/) |
| API health | FastAPI | [Health endpoint](https://formsathi-api.onrender.com/api/v1/health) |
| Conversational endpoint | POST `/api/v1/chat` | Citizen-safe AI chat |
| Interactive API docs | Swagger UI | [OpenAPI docs](https://formsathi-api.onrender.com/docs) |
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
| Deployment | Netlify (primary frontend) · Vercel (backup frontend) · Render (API) |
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

## 🔌 Integration configuration

The currently deployed chat prototype is anonymous: it does not show a login flow. Chat history and analyzed-document context are stored in browser `localStorage`, so they persist across refreshes in the same browser but do not sync across devices or browsers. The frontend sends API requests through a same-origin Vercel rewrite to the Render API, avoiding a browser-to-Render CORS dependency. The repository still contains Supabase schema/auth migrations from an earlier authenticated architecture; those migrations are not evidence that the live anonymous prototype currently uses Supabase Auth or durable Supabase document storage. The Render service is managed from a separate deployment repository, so its environment variables and deployment source must be checked in that Render project.

## 🧪 Quality checks

GitHub Actions runs backend tests/lint and the Vite production build on pushes and pull requests.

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

- Document analysis is opt-in; uploading does not automatically call an AI provider.
- Use an AI provider appropriate for the sensitivity of the document.
- Extracted evidence improves traceability but is not a guarantee of semantic correctness.
- The current anonymous backend endpoints store uploaded files and extracted JSON records in the Render instance's local filesystem. That storage is not durable across instance replacement/redeploy and is not user-isolated by login ownership.
- Browser chat history and document context are saved in `localStorage`; clearing browser data removes them, and they are not available on another device.
- Do not upload sensitive personal documents to the public prototype until private per-user authorization and durable storage are enabled.
- Supabase migrations remain in the repository for a possible authenticated architecture, but the current anonymous chat/document endpoints do not demonstrate that this storage path is active.
- Encryption-at-rest is provided by the hosting/storage providers. Background jobs, retries across restarts, and full recovery are not implemented yet.
- Verify eligibility, deadlines, benefit amounts, and application decisions with the official department.

**Never commit secrets.** Keep API keys and private environment values in deployment settings or local `.env` files excluded from Git.

## 🗺️ Roadmap

- [x] Supabase authentication and per-user document ownership
- [x] Private Supabase document storage and RLS
- [x] Persist document analyses and authenticated chat history
- [x] Official government source portal catalog and retrieval
- [x] Durable private object storage and database-backed document metadata
- [x] Provider-managed encryption at rest
- [ ] Background processing, retry and recovery
- [x] Official portal discovery with keyword retrieval
- [ ] Automated source freshness checks and scheme-specific verified records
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

[Live App (Vercel)](https://form-sathi-khaki.vercel.app/) · [API](https://formsathi-api.onrender.com/) · [API Docs](https://formsathi-api.onrender.com/docs)

</div>


## Universal scheme discovery

The anonymous chat can retrieve scheme information without a PDF upload. The backend
uses free DuckDuckGo HTML search with an independent Google HTML fallback, then filters results to Indian government
domains (`.gov.in`, `.nic.in`, and government domains) before opening pages. If no
government result is found, it tries a limited institutional fallback (`.ac.in` and
`.edu.in`); general blogs and commercial SEO domains are not used as sources.

Retrieved page excerpts are supplied to the existing OpenAI-compatible chat model as
untrusted evidence. The model is instructed to cite only sources included in the request,
avoid invented deadlines/amounts/documents, identify unverified details, and remember
scheme context from recent messages. The frontend displays source links, source type,
and retrieval date.

Retrieval is deliberately optional: timeouts, blocked pages, empty results, or rate limits
fall back to the existing scheme-source directory (when configured) or a transparent
no-live-retrieval response. A process-local cache holds normal queries for up to four
hours and volatile eligibility/deadline/amount/document queries for twenty minutes;
negative results are cached for five minutes. This cache is not durable across Render
restarts. No paid search API or new database service is required.

The SVMCM guideline snapshot remains a separate bundled knowledge context. Uploaded
documents remain a third, distinct context. When sources conflict, the assistant is
instructed to explain the conflict rather than silently combine them.

**Deployment note:** the backend code changes require a redeploy of the existing
`formsathi-api` Render service. The service was not visible in the connected Render
workspace during this task, so the new retrieval code is committed but its live runtime
cannot be claimed as deployed or verified until that service builds this repository's
`main` branch (or its backend source is updated from these commits).
