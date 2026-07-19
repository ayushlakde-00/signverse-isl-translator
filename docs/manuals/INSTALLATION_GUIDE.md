# Installation Guide

## Option A — Docker Compose (recommended, matches production)

### Prerequisites
- Docker Engine + Docker Compose v2
- ~4GB free disk (MarianMT + spaCy models) and internet access for first build

### Steps

```bash
git clone <your-repo-url> isl-translator
cd isl-translator
cp .env.example .env
# Edit .env: set SECRET_KEY, JWT_SECRET_KEY to long random strings.
# Optionally set ANTHROPIC_API_KEY for the LLM-assisted gloss path.

docker-compose up --build
```

- Frontend: http://localhost:3000
- Backend API: http://localhost:5000/api
- Swagger docs: http://localhost:5000/api/docs/
- MySQL: localhost:3306 (credentials from `.env`)

`database/schema.sql` and `database/seed_data.sql` run automatically on
first boot via MySQL's init-script mechanism — no manual migration needed
for a fresh install.

**Demo login**: `demo_user` / `User@123` (or `admin` / `Admin@123` for the
admin dashboard) — see `database/seed_data.sql`.

## Option B — Local Development (no Docker, SQLite)

### Backend

```bash
python3 -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt
pip install "https://github.com/explosion/spacy-models/releases/download/en_core_web_sm-3.8.0/en_core_web_sm-3.8.0-py3-none-any.whl"

cp .env.example .env
# Edit .env: DATABASE_URL=sqlite:///instance/isl_dev.db (already the default)

export FLASK_APP=backend.wsgi:app
export FLASK_ENV=development
python -m backend.wsgi
```

The SQLite database and tables are created automatically via
`db.create_all()` on first app-context use in dev mode. To seed demo data
into SQLite, adapt the INSERT statements in `database/seed_data.sql`
(written for MySQL syntax — mainly `JSON_OBJECT()`/`JSON_ARRAY()` calls
need translating to Python-side inserts for SQLite) or run the app and
register a fresh account through the UI.

### Frontend

```bash
cd frontend
npm install
cp .env.example .env    # sets VITE_API_BASE_URL=http://localhost:5000/api
npm run dev
```

Visit http://localhost:3000 (Vite dev server proxies `/api` to the Flask
backend per `vite.config.js`).

## Regenerating Avatar Animation Clips

If you edit `avatar/generate_clips.py` (add a gesture primitive or a new
clip spec):

```bash
python3 avatar/generate_clips.py
```

This regenerates both `avatar/animations/*.json` (source of truth) and
`frontend/src/assets/animations/clip_library.json` (what the frontend
bundles) together, so they never drift out of sync.

## Running Tests

```bash
# Backend (from repo root)
pip install -r requirements.txt
pytest

# Frontend
cd frontend
npm install
npm test
```

## Common Issues

| Symptom | Fix |
|---|---|
| `ModuleNotFoundError: No module named 'en_core_web_sm'` | Run the spaCy model install command above — `pip install -r requirements.txt` alone doesn't include the language model |
| MarianMT translation hangs or fails on first Hindi/Marathi request | Needs internet access to download the model once; check `HF_HOME` in `.env` has write access |
| `docker-compose up` fails on `db` health check | First boot can take 30-60s for MySQL to initialize; re-run `docker-compose up` if it times out once |
| Frontend shows CORS errors | Confirm `CORS_ORIGINS` in backend `.env` includes your frontend's actual origin |
