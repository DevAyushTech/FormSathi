# Frontend deployment (static Vite site)

Build settings:
- Root directory: `frontend`
- Build command: `npm ci && npm run build`
- Publish/output directory: `dist`

The site is a Vite multi-page application. The build produces static files in `frontend/dist`.

For Netlify, the existing `frontend/public/_redirects` file is copied into the build output. For other static hosts, configure equivalent fallback/routing behavior if needed.

## Current integration status
- Supabase project, schema and private `user-documents` bucket are provisioned.
- Backend Supabase client is configured through `SUPABASE_URL`, `SUPABASE_ANON_KEY` and `SUPABASE_BUCKET_NAME`.
- No Supabase Auth UI/session flow is implemented yet.
- Existing document and analysis API endpoints still use local filesystem repositories and are unauthenticated.
- Do not expose backend AI credentials or Supabase secret/service-role keys in frontend environment variables.
- Do not upload personal documents to the current unauthenticated API on a public deployment. Implement and test authentication + ownership checks before enabling private per-user document storage.

## Backend deployment notes
- Backend root directory: `backend`
- Install: `pip install -r requirements.txt`
- ASGI application: `app.main:app`
- Start command: `uvicorn app.main:app --host 0.0.0.0 --port ${PORT:-8000}` (use the platform's port-variable syntax if it differs).
- Set `ENVIRONMENT=production`, `DEBUG=false`, `LOG_LEVEL=INFO`, `AI_PROVIDER`, `AI_MODEL`, `AI_API_KEY`, `AI_BASE_URL`, `TESSERACT_EXECUTABLE`, `OCR_LANGUAGE`, `CORS_ORIGINS`, `SUPABASE_URL`, `SUPABASE_ANON_KEY`, and `SUPABASE_BUCKET_NAME` in the hosting provider's secret/environment settings.
- Configure CORS to the exact deployed frontend origin(s).
- Current local document storage is ephemeral on many hosting platforms; persistent storage or Supabase Storage integration is required before relying on uploaded files across restarts/deploys.
