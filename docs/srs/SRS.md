# Software Requirements Specification (SRS)

**Project:** AI-Based Text to Sign Language Translation System Using NLP and 3D Avatar
**Version:** 1.0
**Status:** Modules 1-10 implemented and tested (see `docs/PROGRESS.md`)

---

## 1. Introduction

### 1.1 Purpose
This document specifies the functional and non-functional requirements for
a web application that translates English, Hindi, and Marathi text into
Indian Sign Language (ISL), rendered as a real-time animated 3D avatar.

### 1.2 Scope
The system covers: multi-language text input, NLP-based ISL gloss
generation, 3D avatar animation, user accounts, translation history,
feedback collection, analytics, and administrative tools. It does not cover
sign-to-text (reverse) translation or live video sign-language recognition.

### 1.3 Intended Audience
Final-year engineering evaluators, developers extending the system, and
end users (Deaf/hard-of-hearing individuals, ISL learners, interpreters).

---

## 2. Overall Description

### 2.1 Product Perspective
A three-tier web application: React/Three.js frontend, Flask REST API
backend, MySQL/SQLite relational database, with a Python NLP/AI pipeline
and an optional external LLM API call.

### 2.2 User Classes

| Class | Description | Access |
|---|---|---|
| Guest | Unauthenticated visitor | Home page only |
| Registered User | Standard account | Translator, History, Favorites, Feedback, Analytics (own), Settings |
| Administrator | Elevated role | Everything a User has, plus user management, audit log, sign dictionary CRUD, global analytics |

### 2.3 Operating Environment
- **Server**: Linux container (Docker), Python 3.11, Flask + Gunicorn
- **Database**: MySQL 8.x (production) or SQLite (development)
- **Client**: Any modern browser with WebGL support (Chrome, Edge, Firefox, Safari — voice input requires Web Speech API, currently Chrome/Edge only)

---

## 3. Functional Requirements

### FR-1 Authentication
- FR-1.1 Users can register with username, email, password (min 8 chars, ≥1 letter, ≥1 digit)
- FR-1.2 Users can log in with username or email
- FR-1.3 Sessions use JWT access (30 min) + refresh (7 day) tokens
- FR-1.4 Logout revokes the token immediately (server-side blocklist, not just client-side discard)
- FR-1.5 Accounts lock for 15 minutes after 5 consecutive failed login attempts

### FR-2 Translation Pipeline
- FR-2.1 System detects input language (English/Hindi/Marathi) automatically
- FR-2.2 Hindi/Marathi input is machine-translated to English before further processing
- FR-2.3 English text undergoes spell and grammar correction
- FR-2.4 System performs tokenization, POS tagging, dependency parsing, NER, and lemmatization
- FR-2.5 System generates ISL gloss via a rule-based engine (always available) and, if configured, an LLM-assisted engine, combined via a confidence-weighted hybrid decision
- FR-2.6 System automatically falls back to the rule-based gloss when AI-assisted confidence is below threshold
- FR-2.7 Gloss tokens are matched against a sign dictionary; unmatched words are fingerspelled letter-by-letter
- FR-2.8 System returns a confidence score (0.0-1.0) reflecting both gloss-generation and dictionary-match confidence
- FR-2.9 System generates an ordered animation sequence for avatar playback

### FR-3 3D Avatar
- FR-3.1 Avatar renders in real time (no prerecorded video)
- FR-3.2 Avatar plays the generated animation sequence with cross-fade blending between signs
- FR-3.3 Avatar plays an idle animation when no sequence is active
- FR-3.4 User can control avatar playback speed (0.25x-3.0x)
- FR-3.5 User can select an avatar color theme
- FR-3.6 User can replay the most recent animation on demand

### FR-4 History, Favorites, Feedback
- FR-4.1 Every translation is saved to the user's history automatically
- FR-4.2 Users can search/filter history by language and free text
- FR-4.3 Users can delete their own history entries
- FR-4.4 Users can favorite/unfavorite/relabel translations
- FR-4.5 Users can submit feedback per translation: correct/incorrect, corrected gloss, missing sign, animation issue, free-text comment
- FR-4.6 Administrators can mark feedback as reviewed

### FR-5 Analytics
- FR-5.1 Users see personal stats: translation count, average confidence, language/gloss-source breakdown, top gloss tokens, feedback approval rate
- FR-5.2 Administrators see system-wide equivalents plus total users and unreviewed feedback count

### FR-6 Administration
- FR-6.1 Administrators can list/promote/demote/deactivate users
- FR-6.2 Administrators can view an audit log of all administrative actions
- FR-6.3 Administrators can add/edit/delete sign dictionary entries

### FR-7 Settings & Accessibility
- FR-7.1 Users can set preferred input language, UI theme (light/dark), avatar theme/speed
- FR-7.2 Users can enable high-contrast mode, large text, and reduced motion

### FR-8 Innovative Features
- FR-8.1 Speech-to-text input (Web Speech API)
- FR-8.2 Text-to-speech playback of the translated English text
- FR-8.3 Downloadable PDF translation report
- FR-8.4 Downloadable gloss text file
- FR-8.5 Offline translation history cache (IndexedDB) with automatic fallback when the network is unavailable
- FR-8.6 Keyboard shortcuts for theme toggle and navigation

---

## 4. Non-Functional Requirements

| ID | Requirement | Verification |
|---|---|---|
| NFR-1 | Passwords hashed with bcrypt, never stored/logged in plaintext | `tests/unit/test_models.py` |
| NFR-2 | All mutating API inputs validated server-side | Marshmallow schemas, `tests/api/` |
| NFR-3 | SQL injection resistant (parameterized queries only) | Verified via ORM-only audit + `tests/security/test_security.py` |
| NFR-4 | API responses carry security headers (CSP, X-Frame-Options, etc.) | `tests/security/test_security.py` |
| NFR-5 | Role-based access strictly enforced on admin/global-analytics routes | `tests/security/test_security.py` |
| NFR-6 | System must degrade gracefully if the optional LLM API is unavailable | `ai/gloss/engine.py` fallback logic, tested |
| NFR-7 | Translation pipeline responds in well under 1 second for dictionary-covered input (excluding cold-start model loading) | Observed ~15ms warm in integration tests |
| NFR-8 | Frontend must build without errors across all pages | Verified via `npm run build` (Modules 7, 8) |
| NFR-9 | Test suite must cover unit, integration, API, and security layers | 110 tests, 87% backend coverage (Module 10) |
| NFR-10 | Application usable with keyboard navigation and screen-reader-friendly semantic HTML | Partial — see `docs/manuals/USER_MANUAL.md` accessibility section |

---

## 5. External Interface Requirements

- **REST API**: JSON over HTTPS, documented via Swagger at `/api/docs/` and `docs/API_DOCUMENTATION.md`
- **Database**: MySQL 8.x wire protocol (prod) / SQLite file (dev)
- **Optional external service**: Anthropic API (`api.anthropic.com`) for LLM-assisted gloss generation — entirely optional, system runs without it

---

## 6. Constraints

- No internet access required for the core translation pipeline once
  Hindi/Marathi models are cached locally (MarianMT) — see `docs/PROGRESS.md`
  for the one documented exception (first-run model download)
- 3D avatar is built from primitive geometry, not a licensed/downloaded
  character model, to guarantee zero external asset dependency
- LLM-assisted gloss generation is opt-in via `ANTHROPIC_API_KEY`; omitting
  it does not degrade core functionality, only removes the AI-assisted
  confidence-boost path
