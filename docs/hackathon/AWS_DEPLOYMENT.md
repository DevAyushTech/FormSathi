# AWS deployment runbook (prototype)

> This is a deployment checklist, not a claim that FormSathi is already hosted on AWS. Complete it in the team's AWS account, verify the live URL, then update the submission documents.

## 1. Before provisioning
1. Sign in to the AWS account and confirm Free Tier/credit eligibility in Billing.
2. Select the Mumbai region (`ap-south-1`) unless account availability requires another region.
3. Create an AWS Budget alert (for example, a low monthly threshold) before launching resources.
4. Never commit AWS access keys, AI provider keys, private PDFs or production environment files.

## 2. Provision a small EC2 host
1. Launch a Free Tier-eligible micro instance available to the account (for example, an eligible `t3.micro` where offered).
2. Use a supported Ubuntu LTS image and a small encrypted EBS root/data volume.
3. Create a security group allowing SSH only from the administrator's current IP and HTTP/HTTPS from the internet. Do not expose the FastAPI port directly.
4. Attach an instance profile with least-privilege access only to the intended private S3 backup bucket.
5. Configure a persistent EBS data mount and point `DOCUMENT_STORAGE_DIR` to that mount.

## 3. Install and run
Install Docker Engine and the Compose plugin, clone the public repository, and build the backend image from `backend/Dockerfile` if present; otherwise use the documented Python 3.12 environment and install `backend/requirements.txt`.

Configure production environment variables outside Git:
- `ENVIRONMENT=production`
- `DEBUG=false`
- `LOG_LEVEL=INFO`
- `AI_PROVIDER`, `AI_MODEL`, `AI_BASE_URL`, `AI_API_KEY` (only if AI analysis is enabled)
- `DOCUMENT_STORAGE_DIR` pointing to the persistent EBS mount
- `OCR_ENABLED` and Tesseract language settings as required
- `CORS_ORIGINS` restricted to the deployed site origin

Run FastAPI bound to localhost behind a reverse proxy. Configure HTTPS with a domain and an ACME-capable reverse proxy. If no domain is available, do not claim HTTPS is configured.

## 4. Frontend and routing
Build the Vite frontend using the production API base/rewrite configuration. Serve the built static files from the same host or a private S3 origin. Route `/api/*` to FastAPI through the reverse proxy. Verify that direct refreshes on every frontend route work.

## 5. Backups and observability
- Create a private S3 bucket with public access blocked and default encryption enabled.
- Back up the persistent data directory to S3 on a controlled schedule; test a restore.
- Send application and system logs to CloudWatch where configured.
- Check `/api/v1/health` after deployment and monitor logs for startup errors, provider timeouts and disk pressure.
- Set a lifecycle policy for old backups and uploaded demo data.

## 6. Final smoke test
- Open the deployed URL in an incognito browser.
- Upload a non-sensitive sample PDF.
- Confirm extracted page text and upload status.
- Run analysis only if an AI provider is configured.
- Confirm page citations, ambiguity/conflict warnings and retry behavior.
- Refresh the page and verify expected persistence.
- Check API health, browser console, server logs and disk usage.
- Record the exact AWS URL, region, instance type, services actually used and date/time tested.

## Cost and safety notes
AWS pricing and Free Tier eligibility depend on account age, plan, region and current service rules. Check the Billing console before provisioning. The AI provider may charge separately. Terminate unused resources after the demo if no longer needed, but preserve required evidence and backups first.
