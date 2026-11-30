# FormSathi — Build Summary
## Current implementation

| Layer | Technology | Purpose |
|---|---|---|
| Frontend | Vite, JavaScript, HTML, CSS | Responsive citizen-facing web app |
| API | Python, FastAPI, Pydantic | Upload, extraction, analysis and chat endpoints |
| PDF processing | PyMuPDF | Page-aware text extraction |
| OCR | Tesseract (optional/configurable) | Text extraction from scans and images |
| AI integration | Configurable OpenAI-compatible provider adapter | Structured extraction and conversational assistance |
| Evidence validation | Schema and source-excerpt validation | Reject unsupported facts and preserve source references |
| Persistence (current) | Local files and JSON records | Prototype document and analysis storage |
| Quality | Pytest, Ruff, GitHub Actions | Automated backend tests, lint and frontend build |

## AWS target deployment (not yet verified as live)

The hackathon asks for a working build deployed on AWS Free Tier. The current public demo is on Vercel + Render; these are not AWS services. The following AWS deployment plan is proposed and must be completed before claiming AWS deployment:

| AWS service | Intended use | Reason |
|---|---|---|
| Amazon EC2 (Free Tier-eligible instance / available AWS credits) | Host FastAPI, static frontend and reverse proxy | Keeps the existing Python API architecture with minimal code changes |
| Amazon EBS | Persistent application data volume | Keeps uploaded prototype files and JSON records across process restarts; not a substitute for backups |
| Amazon S3 | Store release artifacts and encrypted backups; optionally static assets | Durable object storage and simple recovery path |
| Amazon CloudWatch | EC2/application logs and basic alarms | Diagnose API failures, resource pressure and service health |
| AWS IAM | Instance role with least-privilege access to the specific S3 bucket | Avoid long-lived AWS keys on the server |

### Deployment shape
Browser → HTTPS reverse proxy on EC2 → FastAPI API + static frontend. Uploaded documents and analysis records use a persistent EBS-backed data directory. Backups are copied to a private S3 bucket. CloudWatch collects logs and basic operational signals.

### Important deployment conditions
- The table above describes the **target architecture**, not proof that AWS resources have been provisioned.
- Confirm account Free Tier/credit eligibility, region, service quotas and estimated charges before creating resources.
- Set an AWS Budget alert and avoid NAT Gateway, load balancers and always-on paid managed services for this prototype.
- Use an EC2 instance role, restrict inbound traffic, enable HTTPS, keep secrets out of Git, and configure a persistent EBS mount.
- Do not expose the upload directory as a public static path.
- The existing local file repository is single-instance prototype storage. Multi-instance scale-out and durable background queues are outside this MVP.

## Current known limitations
- FastAPI BackgroundTasks is in-process and best-effort; it is not a durable queue.
- Local JSON/file persistence can be lost if the instance or storage is removed; the target AWS plan requires a persistent EBS volume and backups.
- AI analysis requires a configured provider key and may incur provider charges; AWS hosting does not make third-party AI inference free.
- OCR quality depends on scan quality and language configuration.
- FormSathi does not authenticate the user or submit a government application.
