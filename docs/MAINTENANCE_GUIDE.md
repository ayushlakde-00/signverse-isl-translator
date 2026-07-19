# Maintenance Guide

## Adding a New Sign to the Dictionary

1. **If an existing gesture primitive fits** (e.g. a new greeting similar
   to HELLO): add an entry to `CLIP_SPECS` in `avatar/generate_clips.py`
   reusing an existing primitive function, then run
   `python3 avatar/generate_clips.py` — this regenerates both
   `avatar/animations/*.json` and `frontend/src/assets/animations/clip_library.json`.
2. **If no primitive fits**: write a new gesture primitive function in
   `avatar/generate_clips.py` (see the existing ~14 for the pattern —
   return `{bone_name: [keyframes]}`), reference it in `CLIP_SPECS`, regenerate.
3. Add the corresponding row via **Admin → Sign Dictionary** in the UI
   (or `POST /api/admin/dictionary`), referencing the new clip's ID (query
   `GET /api/admin/dictionary` or the DB directly to find it after seeding,
   or add it to `database/seed_data.sql` for a fresh install).
4. Bone names used must exist in `avatar/rig/rig_definition.json` — the
   generator validates this automatically and raises an error naming any
   invalid bone before writing any files.

## Extending the Rule-Based Gloss Engine

`ai/gloss/rule_based.py` is a single well-isolated module. To add a new
grammar rule (e.g. handling a new sentence pattern):
1. Add the rule inside `_generate_clause_gloss()`.
2. Add a test case to `tests/unit/test_rule_based_gloss.py` proving the
   new behavior.
3. Run `pytest tests/unit/test_rule_based_gloss.py -v` to confirm nothing
   else regressed.

## Adding a New API Endpoint

1. Add the route to the relevant blueprint in `backend/app/api/`, or
   create a new blueprint file following the pattern of any existing one
   (Marshmallow schema validation → ownership/role check → SQLAlchemy →
   consistent JSON response).
2. Register the blueprint in `backend/app/__init__.py` if it's new.
3. Add a Marshmallow schema to `backend/app/utils/schemas.py` if the
   endpoint accepts a body.
4. Add API tests under `tests/api/`.
5. Add a row to the table in `docs/API_DOCUMENTATION.md`.

## Adding a New Frontend Page

1. Create `frontend/src/pages/NewPage.jsx`.
2. Add the route in `frontend/src/App.jsx` (inside `<ProtectedRoute>` or
   `<AdminRoute>` if it needs auth).
3. Add a service function to the relevant file in `frontend/src/services/`
   if it calls a new endpoint.
4. Add a nav link in `frontend/src/components/Navbar.jsx` if it should be
   user-facing.

## Database Schema Changes

1. Edit the SQLAlchemy model in `backend/app/models/`.
2. Update `database/schema.sql` to match (keeps the MySQL fresh-install
   path in sync with the ORM).
3. Generate a migration once the app factory is used interactively:
   `flask db migrate -m "description"` then `flask db upgrade`.
4. Update `docs/diagrams/er_diagram.md` and `docs/diagrams/class_diagram.md`
   if the change affects relationships.

## Known Technical Debt / Future Improvements

| Item | Why it's not done | Suggested approach |
|---|---|---|
| No API versioning (`/api/v1/`) | Not needed yet at this scale | Add a version prefix before any breaking change ships |
| Refresh tokens in `localStorage`, not httpOnly cookies | Simpler for a demo SPA (see `SECURITY.md`'s CSRF section) | Move to httpOnly cookie + add CSRF token if hardening further |
| No dedicated admin feedback-triage inbox page | Time-boxed for this build | Add `GET /api/feedback?reviewed=false` + an Admin tab |
| Frontend has no page-level integration tests | Needs an API-mocking layer | Add MSW (Mock Service Worker) and test each page's data flow |
| Rate limiter uses in-memory storage | Fine for single-process dev | Set `RATELIMIT_STORAGE_URI` to Redis for multi-worker production |
| MarianMT/LanguageTool untested in this sandbox | No internet access to model hosts during this build | Verify both live once deployed with real internet access |
| Sign dictionary only has ~23 entries | Scope of a demo build | Bulk-import a larger ISL lexicon via a CSV import script into `sign_dictionary` |

## Dependency Updates

```bash
# Backend — check for vulnerabilities
pip install pip-audit && pip-audit

# Frontend
cd frontend && npm audit
```

Review `requirements.txt` and `frontend/package.json` pins periodically;
both are exact-pinned deliberately (see `SECURITY.md`), so updates are a
manual, reviewed action rather than automatic.

## Logs

Backend logs: `backend/logs/app.log` (rotating, 5MB × 5 backups). Check
here first for any 500 errors — `backend/app/utils/error_handlers.py`
logs the full stack trace for any 5xx while returning only a generic
message to the client.
