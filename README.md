# LangEasy

A friendly language-learning platform for short daily sessions. Phase 1 is a React + FastAPI + PostgreSQL MVP with no AI features and no mandatory paid hosting.

**Current status:** Phase 5 — core learning engine. Email verification still needs a chosen SMTP provider.

**GitHub repository:** [https://github.com/shreyasurbhisinha/LangEasy.git](https://github.com/shreyasurbhisinha/LangEasy.git)

Remote accounts other than this owner-specified GitHub repository are not created or selected without permission.

## Documents

| Document | Purpose |
|---|---|
| [PROJECT_RULES.md](PROJECT_RULES.md) | Authoritative product, stack, schema, API, and phase rules |
| [docs/PHASE0_DECISIONS.md](docs/PHASE0_DECISIONS.md) | Repository findings, conflicts, missing requirements, and approved defaults |
| [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) | System architecture and module boundaries |
| [docs/DATABASE.md](docs/DATABASE.md) | ER diagram, tables, constraints, and proposed schema additions |
| [docs/API.md](docs/API.md) | `/api/v1` contract, auth, pagination, and error codes |
| [docs/SECURITY.md](docs/SECURITY.md) | Security requirements and Phase 0 controls |
| [docs/DEPLOYMENT.md](docs/DEPLOYMENT.md) | Free-tier hosting limits, backups, and cold starts |
| [docs/DEVELOPMENT_CHECKLIST.md](docs/DEVELOPMENT_CHECKLIST.md) | Phase-by-phase implementation checklist |

## Stack

- Frontend: React, TypeScript, Vite, Tailwind CSS, shadcn/ui, React Router, TanStack Query
- Backend: FastAPI, Pydantic, SQLAlchemy 2.x, Alembic, PostgreSQL
- Auth: Supabase Auth with email/password and Google sign-in
- Hosting: Cloudflare Pages, Render free web service, Supabase free tier

## Local setup

Python 3.14 and Node.js 24 are used locally. PostgreSQL 18 is installed on this machine.

### Backend

```powershell
cd backend
py -3.14 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
copy .env.example .env
```

Edit `backend/.env` and set `DATABASE_URL` with the local PostgreSQL username and password. Then:

```powershell
.\.venv\Scripts\python.exe -m alembic upgrade head
.\.venv\Scripts\python.exe -m uvicorn app.main:app --reload --port 8000
```

Health check: [http://localhost:8000/health](http://localhost:8000/health)

### Frontend

```powershell
cd frontend
npm install
copy .env.example .env
npm run dev
```

App: [http://localhost:5173](http://localhost:5173)

## Tests

```powershell
cd backend
.\.venv\Scripts\python.exe -m pytest
.\.venv\Scripts\python.exe -m ruff check app tests

cd ..\frontend
npm test
npm run build
```

## Secrets

Copy `.env.example` files only. Never commit `.env`, database passwords, or Supabase service-role keys.
