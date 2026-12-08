# Rahnuma: Multilingual Legal Guidance Assistant

Rahnuma is a multilingual citizen legal-aid assistant that gives general
information about Punjab and applicable federal law in Pakistan. It supports
English, Urdu, Roman Urdu and Punjabi in the interface. The React (Vite)
frontend connects to a FastAPI backend, Supabase Auth and Supabase Postgres.

> **Important:** Rahnuma provides general legal information only. It is not
> legal advice. Verified legal retrieval (RAG) is not included in the current
> build, so answers do not contain verified statute citations, and the
> assistant must not invent statutes, case names, citations or official
> contact details.

## Features

- Text questions and voice input (microphone button converts speech to text)
- Four interface languages: English, Urdu (right-to-left), Roman Urdu, Punjabi
- Automatic legal-topic detection by the AI, with a confidence threshold and an
  `unknown` fallback
- Option for the user to correct the detected topic (the correction is kept)
- Streaming answers and saved conversation history
- Anonymous sessions (no sign-up), protected by row-level security
- Accessibility controls: adjustable font size, large touch targets, kiosk mode
- Privacy warning not to share CNIC numbers, and a disclaimer on every answer

## Project status

| Area                                               | Status               |
| -------------------------------------------------- | -------------------- |
| Frontend, backend API, database, anonymous auth    | Implemented          |
| AI topic classification and category override      | Implemented          |
| Voice input (speech to text)                       | Implemented          |
| Retrieval, legal corpus, embeddings, vector search | Planned (semester 8) |
| Answer verification, citations, text-to-speech     | Planned (semester 8) |

## Requirements

- Python 3.12 or 3.13 (not 3.14)
- Node.js LTS and npm
- A Supabase project
- A Google AI Studio API key for Gemini responses

## Project structure

```
legal-aid-consultant-starter/
  backend/      FastAPI app (api, core, db, models, schemas, services, tests)
  frontend/     React + Vite app
  supabase/     SQL migrations
  data/         Reserved for legal documents (later)
  docs/
```

## Supabase setup

1. Create a Supabase project.
2. Enable anonymous sign-ins: **Authentication → Sign In / Providers → Allow
   anonymous sign-ins**.
3. Run `supabase/migrations/20261116154144_initial_schema.sql` **once** in the
   Supabase **SQL Editor**. It creates the profiles, legal categories,
   conversations, messages and feedback tables, with row-level security
   enabled and forced on each table. The application never runs migrations
   automatically.
4. Get the connection string from **Connect**. Use the **session pooler**
   (port 6543) with the `postgresql+asyncpg://` prefix.
   and see "prepared statement" errors, disable the asyncpg statement cache.
   Keep SSL enabled.
5. Copy the project URL and keys from **Settings → API Keys**:
   - **Publishable key** (`sb_publishable_...`, called the "anon key" in older
     dashboards): used by the frontend and backend.
   - **Secret key** (`sb_secret_...`, called the "service role key" in older
     dashboards): never put it in the frontend.

## Backend setup

From the project folder:

```powershell
cd backend
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements-dev.txt
Copy-Item .env.example .env
```

Edit `backend/.env`:

```
ENV=development
SUPABASE_URL=https://YOUR-PROJECT-REF.supabase.co
SUPABASE_ANON_KEY=your-publishable-key
DATABASE_URL=postgresql+asyncpg://postgres.YOUR-REF:YOUR-PASSWORD@aws-0-REGION.pooler.supabase.com:5432/postgres
LLM_PROVIDER=gemini
LLM_MODEL=gemini-3.5-flash-lite
LLM_API_KEY=your-gemini-key
CATEGORY_CONFIDENCE_THRESHOLD=0.6
CORS_ORIGINS=["http://localhost:5173","http://127.0.0.1:5173"]
```

Notes:

- No spaces around `=` and no quotes around values (except the `CORS_ORIGINS`
  list).
- URL-encode special characters in the database password (for example `@`
  becomes `%40`).
- The secret key is not used for user queries and may be left unset.
- `.env` is only read at startup, so restart the server after editing it.
- `LLM_MODEL` selects the Gemini model used for both category classification
  and answer generation. It defaults to `gemini-3.5-flash-lite`.
- Never commit or print `.env` values.

Start the backend:

```powershell
uvicorn app.main:app --reload
```

Useful addresses:

- API docs: <http://127.0.0.1:8000/docs>
- Health: <http://127.0.0.1:8000/api/v1/health>
- Database health: <http://127.0.0.1:8000/api/v1/health/db>
- Categories: <http://127.0.0.1:8000/api/v1/legal-categories>

Optional database check from `backend`: `python testdb.py`

## Frontend setup

In a second terminal:

```powershell
cd frontend
npm install
Copy-Item .env.example .env
npm run dev
```

Edit `frontend/.env`:

```
VITE_API_BASE_URL=http://127.0.0.1:8000/api/v1
VITE_SUPABASE_URL=https://YOUR-PROJECT-REF.supabase.co
VITE_SUPABASE_ANON_KEY=your-publishable-key
```

- `VITE_SUPABASE_URL` must be exactly the project URL, with nothing after
  `.supabase.co`.
- Only the publishable key belongs here. Everything in this file is visible in
  the browser.
- Restart `npm run dev` after editing `.env`.

Open the app at <http://localhost:5173>.

## Voice input

Click the microphone button in the question box and speak. The speech is
converted to text in the question field .
The browser asks for microphone permission the first time.

## API overview

- `GET /api/v1/health`, `/api/v1/health/db`, `/api/v1/languages`,
  `/api/v1/legal-categories`
- Authenticated conversation list and create, message history, and category
  override endpoints
- `POST /api/v1/chat` returns a server-sent event stream (`meta`, `token`,
  `done`, `error`)
- `POST /api/v1/feedback`

`GET /api/v1/legal-categories?language=ur` returns the localized label for that
language, falling back to English when a translation is missing.

## How a question is handled

1. The browser signs in anonymously with Supabase and receives a token.
2. The frontend sends the question to `POST /api/v1/chat` with the token.
3. The backend verifies the token and asks Gemini to classify the legal topic.
   Unknown topics and low-confidence results are stored as `unknown`.
4. The backend saves the message, generates the answer with the detected topic
   in the prompt, and streams it back.
5. A user-corrected topic is never overwritten by later automatic detection.

## Testing and quality checks

Backend (from `backend`):

```powershell
pytest
ruff check .
```

Frontend (from `frontend`):

```powershell
npm run lint
npm run build
```

The backend tests use a mocked language model, so they do not need an API key.

## Troubleshooting

| Problem                                                 | Likely cause and fix                                                                                                                          |
| ------------------------------------------------------- | --------------------------------------------------------------------------------------------------------------------------------------------- |
| "Could not start an anonymous session"                  | Anonymous sign-ins are off, or `VITE_SUPABASE_URL` / the key is wrong. Restart `npm run dev` after editing `.env`.                            |
| Console shows `your-project-ref`                        | `frontend/.env` is missing or still has placeholders.                                                                                         |
| CORS error in the browser                               | Add the exact frontend address to `CORS_ORIGINS` and restart uvicorn. A backend crash can also appear as CORS, so check the uvicorn terminal. |
| "The legal topic classifier is temporarily unavailable" | The Gemini call failed. Check `LLM_API_KEY` (an `API_KEY_INVALID` error means the key is wrong) and restart uvicorn.                          |
| `TypeError: 'staticmethod' object is not subscriptable` | Running on an old checkout. Use the latest `testing-fixes` branch (adds `from __future__ import annotations`).                                |
| `WinError 32` during `pip install`                      | A running server is locking files. Stop uvicorn, then reinstall, or recreate the `.venv`.                                                     |
| Database health fails                                   | Check `DATABASE_URL` (prefix `postgresql+asyncpg://`, correct password, pooler host).                                                         |

## Security notes

- Never commit `.env` files. Only `.env.example` files belong in Git.
- Never place the secret/service-role key or the Gemini key in the frontend.
- If a key or password is ever exposed (chat, screenshot or commit), rotate it
  immediately in Supabase or Google AI Studio.

## Scope and limitations

- First version covers Punjab and applicable federal law in three domains:
  Tenant and Property, Family, and Employer and Labour.
- Not included: other provinces, mobile app, document generation, lawyer
  recommendation, and case-law search.
- Retrieval-augmented answers with statute and section citations, answer
  verification and text-to-speech are planned for semester 8.

## Team

Maryam Mubbashar, Seerat Fatima, Zukhruf Muntaha and Rameen Jahanzeb.
Supervisor: Sir Nadeem Majeed. Department of Information Technology, FCIT,
University of the Punjab, Lahore.
