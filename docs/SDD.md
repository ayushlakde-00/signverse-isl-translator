# Software Design Document (SDD)

**Project:** AI-Based Text to Sign Language Translation System
**Companion documents:** `docs/srs/SRS.md` (requirements), `docs/ARCHITECTURE.md` (system architecture), `docs/diagrams/` (UML/DFD)

---

## 1. Design Overview

The system follows a layered, modular architecture built in 10 dependency-ordered modules (see `docs/PROGRESS.md` for the full build log):

1. Project scaffolding & config
2. Database layer (SQLAlchemy models + raw SQL schema)
3. Backend core (Flask app factory, JWT auth, RBAC, error handling)
4. AI/NLP pipeline (pure Python, framework-independent)
5. REST APIs (7 Flask blueprints)
6. 3D avatar & animation engine (data-driven rig + procedural clips)
7. Frontend (React SPA)
8. Innovative features (STT/TTS/PDF/offline)
9. Security hardening
10. Testing

Each module has a single, clear responsibility and a documented interface
to the modules around it — this is what let later modules (5-10) build on
earlier ones without needing to modify them.

## 2. Module Design

### 2.1 `ai/` — Pure Python NLP/Gloss Engine
Deliberately has **zero Flask or SQLAlchemy imports**. Every function takes
plain strings/lists and returns plain data structures. This is what makes
it independently unit-testable (`tests/unit/test_rule_based_gloss.py`,
`test_language_detection.py`, `test_gloss_engine.py`) without spinning up a
database or web server.

```
ai/
├── nlp/
│   ├── language_detection.py   # script + statistical hybrid detector
│   ├── translation.py          # MarianMT, lazy-loaded + cached
│   ├── text_correction.py      # SymSpell + LanguageTool, graceful degradation
│   └── linguistic_pipeline.py  # spaCy: tokenize/POS/dep-parse/NER/lemmatize
└── gloss/
    ├── rule_based.py           # deterministic ISL grammar transformation
    ├── llm_assisted.py         # optional Claude API path
    └── engine.py                # hybrid orchestrator + confidence scorer
```

### 2.2 `backend/app/services/` — Integration Layer
Bridges the pure `ai/` layer to the database. `dictionary_service.py`
matches gloss tokens against `SignDictionaryEntry` rows and builds the
animation sequence (with fingerspelling fallback);
`translation_pipeline.py` is the single orchestrator function every API
call goes through.

### 2.3 `backend/app/api/` — Presentation Layer
Seven Flask blueprints, each owning one resource family (auth,
translation, history, favorites, feedback, analytics, settings, admin).
Every mutating endpoint: (1) validates via a Marshmallow schema, (2)
checks ownership/role, (3) persists via SQLAlchemy, (4) returns a
consistent JSON shape. See `docs/API_DOCUMENTATION.md` for the full contract.

### 2.4 `frontend/src/avatar/` — Rendering Engine
Split into a pure-JS core (`animationEngine.js` — keyframe interpolation
and blending, zero Three.js import, independently unit-tested) and a
Three.js/R3F presentation layer (`HumanoidRig.jsx`, `AvatarStage.jsx`) that
applies the engine's computed poses to the rig's bone transforms every
frame.

### 2.5 `frontend/src/pages/` — Application Layer
One React component per route, each composed from `components/` (shared
UI) and `services/` (one thin API-client wrapper per backend blueprint).

## 3. Data Design

See `docs/diagrams/er_diagram.md` for the full entity-relationship diagram
and `database/schema.sql` for the authoritative DDL. Key design decisions:

- **`translations` doubles as history** — no separate history table; the
  History API filters/paginates the same table the Translation API writes to.
- **`sign_dictionary` → `animation_clips`** is many-to-one with
  `ON DELETE RESTRICT`, preventing an animation clip from being deleted
  while a gloss token still depends on it.
- **`token_blocklist`** makes JWT logout a real server-side revocation, not
  just client-side token deletion.

## 4. Interface Design

- **Internal**: `ai/` functions return typed result objects
  (`GlossResult`, `LanguageDetectionResult`, `HybridGlossResult`) with a
  `.to_dict()` method, so the boundary between "Python object for internal
  logic" and "JSON for the API response" is explicit and in one place per type.
- **External (REST)**: JSON request/response, JWT Bearer auth, versioned
  implicitly via the `/api/` prefix (no `/v1/` yet — noted as a future
  consideration in `docs/MAINTENANCE_GUIDE.md`).

## 5. Algorithm Design — ISL Gloss Generation

The rule-based engine (`ai/gloss/rule_based.py`) is the system's core
algorithm. For each clause:

1. Split compound sentences on coordinating conjunctions (spaCy dependency parse)
2. Classify each token: time expression / subject / object / verb / other, dropping articles, copula, and non-negation auxiliaries
3. Reorder: **Time → Subject → Object → Other → Verb** (ISL's dominant SOV order, vs. English SVO)
4. Append `NOT` post-verbally for negation (ISL negates after the verb, English before)
5. Move WH-question words to the end of the sentence (ISL's documented WH-final question order); append `Q` for yes/no questions (representing the non-manual raised-eyebrow marker)
6. Lemmatize and uppercase remaining content words; collapse pronoun forms (I/me/my → I-ME, etc.)

This is a genuine grammatical transformation, not a word-for-word gloss —
verified in `tests/unit/test_rule_based_gloss.py` across questions,
negation, time expressions, and compound sentences.

## 6. Design Patterns Used

| Pattern | Where | Why |
|---|---|---|
| Application Factory | `backend/app/__init__.py` | Isolated app instances per test, no global state |
| Blueprint (Flask) | `backend/app/api/*` | One deployable unit per resource, independently registerable |
| Repository-ish service layer | `backend/app/services/` | Keeps DB queries out of route handlers |
| Strategy | `ai/gloss/engine.py` | Rule-based vs. LLM-assisted gloss strategies, selected by confidence |
| Observer-ish state store | `frontend/src/context/avatarStore.js` (zustand) | Decouples avatar playback state from whichever page triggered it |
| Data-driven configuration | `avatar/rig/rig_definition.json`, `avatar/generate_clips.py` | Adding a new sign/bone doesn't require touching rendering code |
