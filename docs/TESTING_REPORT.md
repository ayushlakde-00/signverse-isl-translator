# Testing Report

## Summary

| Metric | Result |
|---|---|
| Total automated tests | **110** |
| Backend tests (pytest) | 78, all passing |
| Frontend tests (vitest) | 32, all passing |
| Backend coverage (`backend/app` + `ai`) | 87% |
| Bugs found and fixed during testing | 3 (see below) |

All numbers in this report were produced by actually running the suites
during development (Modules 6, 7, 9, 10), not estimated.

## Backend Test Breakdown

| Category | File(s) | Count | Focus |
|---|---|---|---|
| Unit | `tests/unit/test_language_detection.py` | 5 | Script/statistical language detection, avoiding misdetection traps |
| Unit | `tests/unit/test_rule_based_gloss.py` | 10 | ISL grammar transformation rules (SOV order, WH-final, negation, time-fronting, pronoun collapsing) |
| Unit | `tests/unit/test_gloss_engine.py` | 5 | All 4 hybrid engine decision branches, incl. the spec's mandatory low-confidence fallback |
| Unit | `tests/unit/test_models.py` | 5 | Password hashing, serialization safety, lockout state transitions |
| Integration | `tests/integration/test_translation_pipeline.py` | 4 | Full pipeline against a real seeded DB |
| Integration | `tests/integration/test_dictionary_service.py` | 5 | Exact/synonym matching, fingerspelling fallback |
| API | `tests/api/test_auth_api.py` | 7 | Registration, login, token revocation |
| API | `tests/api/test_translation_history_favorites_api.py` | 11 | Ownership checks, search/filter, duplicate prevention |
| API | `tests/api/test_feedback_analytics_settings_api.py` | 10 | Feedback loop, analytics aggregation, settings persistence |
| API | `tests/api/test_admin_api.py` | 5 | RBAC, audit logging, dictionary CRUD |
| Security | `tests/security/test_security.py` | 11 | Brute-force lockout, RBAC bypass attempts, security headers, injection resistance |

## Frontend Test Breakdown

| File | Count | Focus |
|---|---|---|
| `frontend/src/avatar/animationEngine.test.js` | 13 | Keyframe interpolation, pose blending, sequence playback — including replaying the real generated `clip_library.json` |
| `frontend/src/context/avatarStore.test.js` | 8 | Zustand store: sequence playback, speed clamping, theme validation |
| `frontend/src/services/apiClient.test.js` | 7 | Token storage, error message extraction |
| `frontend/src/components/ConfidenceBadge.test.jsx` | 4 | React Testing Library component test |

## Bugs Found During Testing (and fixed)

1. **`lucide-react` missing from `package.json`** (Module 7) — caught by
   `npm run build` failing to resolve the import. Fixed by adding the
   dependency and confirming a clean rebuild.
2. **JWT additional-claims loader received the wrong identity type**
   (Module 3) — caught during live auth-flow testing; Flask-JWT-Extended
   passes the raw `User` object to `additional_claims_loader` before the
   identity loader stringifies it. Fixed and reconfirmed with the full
   auth flow (register → login → protected route → RBAC block → logout →
   revoked-token rejection → refresh).
3. **Naive/aware datetime comparison crash in `User.is_locked()`**
   (Module 9) — caught during live lockout testing; SQLite strips tzinfo
   from `DateTime(timezone=True)` columns on round-trip. Fixed with an
   explicit UTC-normalization step that works identically on SQLite (dev)
   and MySQL (prod), then reconfirmed lockout behavior end-to-end.

Each of these was caught by *running* the code, not by static review —
which is the core argument for the level of live verification done
throughout this build rather than deferring all testing to a single
end-of-project pass.

## Coverage Gaps (documented, not hidden)

- `ai/nlp/translation.py` (MarianMT) has low direct coverage — the model
  itself can't be downloaded/exercised in a sandboxed environment without
  internet access to HuggingFace Hub. The code path is exercised for the
  English-passthrough case; the actual Hindi/Marathi translation call
  needs verification in an environment with real internet access (flagged
  clearly in `docs/PROGRESS.md` since Module 4).
- `ai/nlp/text_correction.py`'s LanguageTool grammar-correction path
  similarly needs a large first-run download not available in the
  development sandbox; it degrades gracefully to a no-op when unavailable,
  which *is* tested, but the "LanguageTool actually corrects a sentence"
  path itself is not.
- Frontend page-level integration tests (e.g. full Translator page render
  + interaction) are not included — component/logic-level tests cover the
  reusable pieces (avatar engine, store, API client, one shared component)
  but page components themselves rely on live API calls that would need
  a mocking layer (e.g. MSW) as a next testing investment.

## How to Reproduce

```bash
# Backend
pip install -r requirements.txt
pytest                          # all 78 tests
pytest --cov=backend/app --cov=ai --cov-report=term-missing   # with coverage

# Frontend
cd frontend && npm install && npm test    # all 32 tests
```
