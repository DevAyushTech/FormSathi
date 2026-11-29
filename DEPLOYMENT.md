# Frontend deployment (Vercel — static Vite site)

## Vercel settings
- Framework preset: **Vite**
- Root directory: `frontend`
- Build command: `npm run build`
- Output directory: `dist`
- Install command: `npm install` (or `npm ci` if a lockfile is present)

The frontend is a Vite multi-page application. Deploy the static build output from `frontend/dist`. Do not configure a catch-all SPA rewrite that redirects every page to `index.html`; preserve Vite's multi-page routes.

## Backend deployment (Render)
- Root directory: `backend`
- Build command: `pip install -r requirements.txt`
- Start command: `uvicorn app.main:app --host 0.0.0.0 --port $PORT`
- The root endpoint `/` returns a welcome response and can be used as the health check.

Set the following environment variables in Render:
`ENVIRONMENT=production`, `DEBUG=false`, `LOG_LEVEL=INFO`, `AI_PROVIDER`, `AI_MODEL`, `AI_API_KEY`, `AI_BASE_URL`, `TESSERACT_EXECUTABLE`, `OCR_LANGUAGE`, `CORS_ORIGINS`, `SUPABASE_URL`, `SUPABASE_ANON_KEY`, and `SUPABASE_BUCKET_NAME`.

Set `CORS_ORIGINS` to the exact Vercel deployed frontend origin(s).

## Current integration/security status
- Supabase project, schema, and private `user-documents` bucket are provisioned.
- Backend Supabase client is configured through `SUPABASE_URL`, `SUPABASE_ANON_KEY`, and `SUPABASE_BUCKET_NAME`.
- Supabase Auth UI/session flow is not implemented yet.
- Existing document and analysis API endpoints still use local filesystem repositories and are unauthenticated.
- Do not upload personal documents to the public API until authentication, user-ownership checks, and persistent storage are implemented and tested.
- Never expose AI API keys or Supabase secret/service-role keys in frontend environment variables.
- Local document storage is ephemeral on many hosting platforms; integrate Supabase Storage or another persistent store before relying on files surviving restarts/deploys.
