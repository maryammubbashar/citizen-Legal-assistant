# Legal Aid Consultant — Starter Project

A small starter for your FYP:
- React + Vite + CSS frontend
- FastAPI backend
- PostgreSQL database
- Health and database connection status shown in the landing screen

This starter intentionally does **not** implement RAG yet. First we verify that frontend → backend → PostgreSQL works.

## Requirements
- Python 3.12 recommended
- Node.js LTS
- PostgreSQL
- Git

## 1. Configure PostgreSQL

Open pgAdmin or psql and create a database and a dedicated user. Example SQL:

```sql
CREATE USER legal_aid_user WITH PASSWORD 'change_this_password';
CREATE DATABASE legal_aid_db OWNER legal_aid_user;
```

If you already have a database/user, you can use those instead.

## 2. Configure backend environment

Open a terminal in VS Code, then:

```powershell
cd backend
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
Copy-Item .env.example .env
```

The backend uses plain Uvicorn; the optional `standard` extra is not needed.
Avoid installing `uvicorn[standard]` on Python versions without a compatible
PyYAML wheel, as pip may try to compile PyYAML and require Microsoft C++ Build
Tools.

Edit `backend/.env` and set `DATABASE_URL` with your PostgreSQL username, password, host, port and database. Example:

```env
DATABASE_URL=postgresql+psycopg://legal_aid_user:change_this_password@localhost:5432/legal_aid_db
```

If PowerShell blocks activation, use this command in the current terminal:
```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\.venv\Scripts\Activate.ps1
```

Run the backend:
```powershell
uvicorn app.main:app --reload
```

Backend should be at http://127.0.0.1:8000
API docs: http://127.0.0.1:8000/docs
Health check: http://127.0.0.1:8000/api/health
Database check: http://127.0.0.1:8000/api/db-status

The backend creates a tiny `app_status` table automatically on startup. This is only a connection test, not the final application schema.

## 3. Run the frontend

Open a **second** VS Code terminal from the project root:

```powershell
cd frontend
npm install
npm run dev
```

Open the local URL printed by Vite (usually http://localhost:5173).

The screen calls the FastAPI health endpoint and database-status endpoint. It displays:
- Backend status
- PostgreSQL connection status
- A “Send test message” button that calls the backend, which checks the DB and records the test message in the temporary status table

## 4. Troubleshooting

- `password authentication failed`: check the username/password in `backend/.env`.
- `database "legal_aid_db" does not exist`: create the database in PostgreSQL.
- `connection refused`: make sure the PostgreSQL service is running and the host/port are correct.
- frontend says backend unavailable: start FastAPI first and keep its terminal open.
- CORS error: make sure the frontend is running at `http://localhost:5173`; this starter allows that origin only.
- if `py` is not recognized, try `python` instead.

## Folder structure

```text
legal-aid-consultant-starter/
├── frontend/
│   ├── src/
│   │   ├── components/
│   │   ├── services/
│   │   ├── App.jsx
│   │   ├── main.jsx
│   │   └── styles.css
│   ├── index.html
│   ├── package.json
│   └── vite.config.js
├── backend/
│   ├── app/
│   │   ├── api/
│   │   ├── core/
│   │   ├── db/
│   │   ├── models/
│   │   ├── schemas/
│   │   ├── services/
│   │   ├── rag/
│   │   └── main.py
│   ├── tests/
│   ├── .env.example
│   └── requirements.txt
├── data/
│   ├── raw/
│   └── processed/
├── docs/
├── .gitignore
└── README.md
```

Some directories are placeholders for later milestones. They are intentionally empty until we implement those features.
