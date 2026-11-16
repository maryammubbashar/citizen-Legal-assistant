# Rahnuma Legal Guidance

Rahnuma is a multilingual citizen legal-aid assistant for general information
about Pakistan law. The existing Vite/React UI is connected to a FastAPI API,
Supabase Auth, and Supabase Postgres. RAG, document ingestion, embeddings, and
vector search are intentionally out of scope. The assistant does not provide
verified legal citations.

## Requirements

- Python 3.12 or 3.13
- Node.js LTS and npm
- A Supabase project
- A Google AI Studio API key for Gemini responses

Recreate the backend virtual environment with Python 3.12 or 3.13 if it was
created with Python 3.14.

## Supabase setup

1. Create a Supabase project and enable anonymous sign-ins under
   **Authentication → Providers → Anonymous**.
2. Run [`supabase/migrations/20261116154144_initial_schema.sql`](supabase/migrations/20261116154144_initial_schema.sql)
   once in the Supabase SQL Editor.
3. Use the Supabase **transaction pooler** connection string for
   `DATABASE_URL`; keep SSL enabled. The backend uses a bounded async connection
   pool and applies authenticated user claims within each transaction.
4. Configure the Supabase project URL and public anon key in both backend and
   frontend environment files. The anon key is public; never put the service
   role key in the frontend.

The migration creates the profiles, legal categories, conversations, messages,
and feedback tables. RLS is enabled and forced for each table. No migration is
run automatically by the application.

## Backend

From the project directory, create and activate a virtual environment, then
install backend and development dependencies:

```powershell
cd backend
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements-dev.txt
Copy-Item .env.example .env
```

Set these values in `backend/.env`:

- `SUPABASE_URL` and `SUPABASE_ANON_KEY` from the Supabase project settings
- `DATABASE_URL` using the transaction pooler URL
- `LLM_PROVIDER=gemini` and `LLM_API_KEY` from Google AI Studio
- `CATEGORY_CONFIDENCE_THRESHOLD` from `0` to `1` (defaults to `0.6`)
- `CORS_ORIGINS` to the local frontend origin(s), or your deployed frontend
- `ENV=development`

`SUPABASE_SERVICE_ROLE_KEY` is not used for user queries and may be left unset.
Never commit or print `.env` values.

Start FastAPI from the `backend` directory:

```powershell
uvicorn app.main:app --reload
```

Useful endpoints:

- API docs: <http://127.0.0.1:8000/docs>
- API health: <http://127.0.0.1:8000/api/v1/health>
- Database health: <http://127.0.0.1:8000/api/v1/health/db>

The optional database connectivity check can also be run from `backend` with
`python testdb.py`.

## Frontend

In another terminal:

```powershell
cd frontend
npm install
Copy-Item .env.example .env
npm run dev
```

Set `VITE_API_BASE_URL` to the backend `/api/v1` URL. Set
`VITE_SUPABASE_URL` and `VITE_SUPABASE_ANON_KEY` to enable anonymous Supabase
Auth. These `VITE_` values are exposed in the browser; never use the service
role key here.

## API and verification

The API provides:

- `GET /api/v1/health`, `/api/v1/health/db`, `/api/v1/languages`, and
  `/api/v1/legal-categories`
- Authenticated conversation list/create, message history, and category override
  endpoints
- `POST /api/v1/chat` as a server-sent event stream
- `POST /api/v1/feedback`

`GET /api/v1/legal-categories?language=ur` returns the localized label for that
language, falling back to English when a category has no translation.

Run backend tests and linting from `backend`:

```powershell
pytest
ruff check .
```

Build the frontend from `frontend`:

```powershell
npm run build
```

Chat responses are general information only and include a legal-information
disclaimer. Until verified legal retrieval is added, the assistant must not
invent statutes, case names, citations, or official contact details.
