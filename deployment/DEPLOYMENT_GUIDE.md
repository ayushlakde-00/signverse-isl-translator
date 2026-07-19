# Deployment Guide

Four deployment paths are documented here, from simplest to most
distributed. All of them assume you've pushed this repository to GitHub
first (see §5).

## 1. Docker Compose — Everything, One Command (Recommended)

Already fully built in Modules 1 and 9. This is the only option that
deploys frontend + backend + database together with a single command and
matches the architecture described in `docs/ARCHITECTURE.md` exactly.

```bash
cp .env.example .env
# Edit .env: SECRET_KEY, JWT_SECRET_KEY (long random strings),
# MYSQL_ROOT_PASSWORD, MYSQL_PASSWORD, CORS_ORIGINS (your real domain)
docker-compose up --build -d
```

Works identically on a bare VM (EC2, DigitalOcean Droplet, a university
lab server) or your own machine. Put Nginx or Caddy in front of it on the
host for TLS termination (Let's Encrypt), since the containers themselves
serve plain HTTP internally (see `docs/ARCHITECTURE.md` §4).

## 2. Render — Backend Only

`deployment/render.yaml` deploys the Flask backend as a Docker web
service. Apply it via Render's dashboard: **New → Blueprint**, point at
your GitHub repo.

**Database note (read before deploying):** Render's native `databases:`
blueprint field provisions PostgreSQL, not MySQL, and
`database/schema.sql` uses MySQL-specific JSON functions
(`JSON_OBJECT()`/`JSON_ARRAY()`). Two honest options:
- Point `DATABASE_URL` (set manually in the Render dashboard, marked
  `sync: false` in the blueprint) at an external managed MySQL — PlanetScale,
  AWS RDS, or DigitalOcean Managed MySQL all work.
- Or adapt `database/schema.sql` to Postgres syntax
  (`jsonb_build_object()`/`jsonb_build_array()` instead of the MySQL
  equivalents) and swap `PyMySQL` for `psycopg2-binary` in
  `requirements.txt`, then use Render's native Postgres.

Set `ANTHROPIC_API_KEY` in the dashboard if using the LLM-assisted gloss
path; it's optional.

## 3. Railway — Backend + Database

`deployment/railway.json` configures the Docker build for Railway. Railway
(unlike Render) offers a **native MySQL plugin** with no adaptation
needed:

1. Create a new Railway project, add a **MySQL** plugin — Railway
   generates `DATABASE_URL` automatically as an environment reference.
2. Add a service from this GitHub repo; Railway picks up
   `deployment/railway.json` and builds `docker/Dockerfile.backend`.
3. Reference the MySQL plugin's connection variables in the backend
   service's environment (Railway's UI lets you reference
   `${{MySQL.DATABASE_URL}}` directly — rename/reshape to
   `mysql+pymysql://...` if Railway's default string uses a different
   driver prefix than SQLAlchemy expects).
4. Run `database/schema.sql` and `database/seed_data.sql` once against the
   provisioned database (Railway's MySQL plugin includes a query console,
   or connect with any MySQL client using the provided credentials).

## 4. Vercel — Frontend Only

`frontend/vercel.json` configures the Vite build, SPA rewrites (so
client-side routing works on refresh), and security headers.

1. Import the repo into Vercel; set **Root Directory** to `frontend`.
2. Framework preset: Vite (auto-detected from `vercel.json`).
3. Set the environment variable `VITE_API_BASE_URL` to your deployed
   backend's URL (e.g., `https://isl-translator-backend.onrender.com/api`).
4. Deploy. Every push to your main branch redeploys automatically.

**Remember**: update the backend's `CORS_ORIGINS` to include the Vercel
domain Vercel assigns you (or your custom domain), or the frontend's API
calls will be rejected by CORS.

## 5. GitHub Setup

```bash
git init
git add .
git commit -m "Initial commit: ISL Translator full-stack application"
git branch -M main
git remote add origin https://github.com/<your-username>/isl-translator.git
git push -u origin main
```

`.gitignore` (Module 1) already excludes `node_modules/`, `__pycache__/`,
`.env`, `instance/`, and model caches — verify `git status` shows nothing
unexpected before your first push.

## 6. Continuous Integration

`.github/workflows/ci.yml` runs automatically on every push/PR to `main`
or `develop`:
1. **backend-tests** — installs `requirements.txt` + the spaCy model, runs
   the full pytest suite (Module 10's 78 tests) with coverage
2. **frontend-tests** — installs npm dependencies, runs the vitest suite
   (32 tests), then a production build to catch build-time errors
3. **docker-build-check** — builds both Dockerfiles (build-only, no push)
   as a sanity check that the images still build cleanly

This means every future change to this codebase is verified against the
same 110-test suite documented in `docs/TESTING_REPORT.md` before it can
be considered safe to deploy — turning "tested once during development"
into "continuously tested."

## Pre-Deployment Checklist

- [ ] `SECRET_KEY` / `JWT_SECRET_KEY` set to long random values (not the `.env.example` defaults — `ProductionConfig.validate()` will refuse to boot otherwise)
- [ ] `CORS_ORIGINS` set to your actual frontend domain(s)
- [ ] `DATABASE_URL` points at a real MySQL instance with `database/schema.sql` + `database/seed_data.sql` applied
- [ ] `RATELIMIT_STORAGE_URI` set to Redis if running more than one backend worker/instance (in-memory rate limiting doesn't share state across processes — see `docs/MAINTENANCE_GUIDE.md`)
- [ ] TLS/HTTPS terminated somewhere in front of the app (reverse proxy, load balancer, or platform-provided — Render/Railway/Vercel all provide this automatically; self-hosted Docker Compose needs Nginx/Caddy + Let's Encrypt added on the host)
- [ ] `ANTHROPIC_API_KEY` set only if you want the optional LLM-assisted gloss path — omit it entirely for a fully self-contained deployment
