# AI-Based Text to Sign Language Translation System (English/Hindi/Marathi → ISL)

A full-stack application that translates natural language text (English, Hindi, Marathi)
into **Indian Sign Language (ISL)** gloss and renders it as real-time 3D avatar animation.

## Architecture

```
Text Input
   │
   ▼
Language Detection (langdetect)
   │
   ▼
Hindi/Marathi → English  (MarianMT, HuggingFace, offline)
   │
   ▼
Spell + Grammar Correction
   │
   ▼
NLP Pipeline (spaCy: tokenize → POS → dependency parse → NER → lemmatize)
   │
   ▼
Gloss Generation
   ├── Rule-Based Engine (ISL grammar transformation)  ─┐
   └── LLM-Assisted Engine (Claude API, optional)       ├─► Confidence Scorer ─► Final Gloss
                                                          ┘
   │
   ▼
Sign Dictionary Matching + Unknown Word Fallback (fingerspelling)
   │
   ▼
Animation Sequence Generation (gloss token → pose keyframes)
   │
   ▼
3D Avatar Rendering (React Three Fiber, custom rigged humanoid)
```

## Monorepo Layout

| Folder        | Purpose |
|---------------|---------|
| `frontend/`   | React + Three.js/R3F client |
| `backend/`    | Flask REST API, auth, business logic |
| `ai/`         | NLP pipeline, gloss engine, translation models |
| `avatar/`     | Rig definition + animation clip library (shared JSON, consumed by frontend) |
| `database/`   | SQL schema, migrations, seed data, ER diagram |
| `docs/`       | SRS, SDD, manuals, UML/DFD diagrams |
| `tests/`      | Unit / integration / API / frontend / security tests |
| `docker/`     | Dockerfiles, compose overrides |
| `deployment/` | Render/Railway/Vercel configs + instructions |

## Documentation

| Document | Purpose |
|---|---|
| [`docs/srs/SRS.md`](docs/srs/SRS.md) | Software Requirements Specification |
| [`docs/SDD.md`](docs/SDD.md) | Software Design Document |
| [`docs/ARCHITECTURE.md`](docs/ARCHITECTURE.md) | System architecture, stack rationale, deployment topology |
| [`docs/API_DOCUMENTATION.md`](docs/API_DOCUMENTATION.md) | Full REST API reference (also live at `/api/docs/` via Swagger) |
| [`docs/manuals/INSTALLATION_GUIDE.md`](docs/manuals/INSTALLATION_GUIDE.md) | Setup instructions (Docker + local dev) |
| [`docs/manuals/USER_MANUAL.md`](docs/manuals/USER_MANUAL.md) | End-user guide |
| [`docs/manuals/ADMIN_MANUAL.md`](docs/manuals/ADMIN_MANUAL.md) | Administrator guide |
| [`docs/TESTING_REPORT.md`](docs/TESTING_REPORT.md) | Test results (110 tests), coverage, bugs found & fixed |
| [`docs/MAINTENANCE_GUIDE.md`](docs/MAINTENANCE_GUIDE.md) | How to extend the system, known technical debt |
| [`docs/research/RESEARCH_PAPER.md`](docs/research/RESEARCH_PAPER.md) | Abstract, literature survey, methodology, algorithms, IEEE references |
| [`docs/diagrams/`](docs/diagrams/) | ER, class, sequence, component, deployment, activity, state, and DFD (levels 0-2) diagrams |
| [`SECURITY.md`](SECURITY.md) | Security checklist and OWASP mapping |
| [`deployment/DEPLOYMENT_GUIDE.md`](deployment/DEPLOYMENT_GUIDE.md) | Docker, Render, Railway, Vercel, GitHub + CI/CD setup |
| [`docs/PROGRESS.md`](docs/PROGRESS.md) | Full module-by-module build log |

## Status

**All 13 planned modules complete.** This is a fully functional, tested,
documented, and deployment-ready full-stack application:

- ✅ Full-stack app: Flask REST API + React/Three.js frontend + MySQL/SQLite
- ✅ Hybrid rule-based + LLM-assisted ISL gloss engine with automatic confidence-based fallback
- ✅ Real-time 3D avatar (36-bone procedural rig, zero external asset dependency)
- ✅ Multi-language input (English, Hindi, Marathi)
- ✅ Full auth/RBAC, feedback loop, analytics, admin dashboard
- ✅ STT, TTS, PDF reports, offline caching
- ✅ 110 automated tests (78 backend + 32 frontend), 87% backend coverage
- ✅ Security hardening: brute-force lockout, security headers, audit logging
- ✅ Full documentation set (SRS, SDD, architecture, manuals, API reference, diagrams)
- ✅ Academic research content with real, verified literature citations
- ✅ Deployment configs for Docker, Render, Railway, Vercel + CI/CD

See `docs/PROGRESS.md` for the complete module-by-module build log,
including every bug found and fixed along the way.

## Quick Start (once Module 3+ lands)

```bash
cp .env.example .env
docker-compose up --build
# Frontend: http://localhost:3000
# Backend:  http://localhost:5000/api
# Swagger:  http://localhost:5000/api/docs
```

## Tech Stack

- **Frontend**: React, Three.js, React Three Fiber, Drei, Tailwind CSS, Framer Motion
- **Backend**: Python, Flask, Flask-JWT-Extended, Flask-CORS, Flask-Limiter
- **AI/NLP**: spaCy, NLTK, HuggingFace Transformers (MarianMT), Sentence-Transformers, langdetect
- **DB**: SQLite (dev) / MySQL (prod)
- **Infra**: Docker, Docker Compose

## License

MIT — see `LICENSE`.
