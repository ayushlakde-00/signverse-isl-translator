# Architecture Document

## 1. System Architecture Diagram

```mermaid
flowchart TB
    subgraph Client["Client (Browser)"]
        UI["React SPA<br/>(pages, components)"]
        Avatar["Three.js / R3F<br/>3D Avatar Engine"]
        SW["Service Worker<br/>(app-shell cache)"]
        IDB["IndexedDB<br/>(offline translation cache)"]
        UI <--> Avatar
        UI <--> IDB
        SW -.caches.-> UI
    end

    subgraph Backend["Backend (Docker container: Flask + Gunicorn)"]
        API["REST API<br/>7 Blueprints"]
        AuthMW["JWT Auth + RBAC"]
        Pipeline["Translation Pipeline<br/>Orchestrator"]
        NLP["ai/ — NLP + Gloss Engine<br/>(framework-independent)"]
        DictSvc["Dictionary Matching<br/>+ Animation Sequencer"]
        API --> AuthMW
        API --> Pipeline
        Pipeline --> NLP
        Pipeline --> DictSvc
    end

    subgraph External["External (Optional)"]
        Claude["Anthropic API<br/>(LLM-assisted gloss)"]
        HF["HuggingFace Hub<br/>(MarianMT model download, first run only)"]
    end

    subgraph Data["Data Layer"]
        DB[("MySQL / SQLite")]
    end

    UI -- "HTTPS / JSON (JWT Bearer)" --> API
    NLP -. "optional, if ANTHROPIC_API_KEY set" .-> Claude
    NLP -. "first-run only, then cached" .-> HF
    API --> DB

    style Client fill:#eef4ff,stroke:#3660f0
    style Backend fill:#f0f9f4,stroke:#2f9e44
    style External fill:#fff4e6,stroke:#e8590c,stroke-dasharray: 5 5
    style Data fill:#f8f0fc,stroke:#9c36b5
```

## 2. Layered View

| Layer | Technology | Responsibility |
|---|---|---|
| Presentation | React 18, Tailwind CSS, React Three Fiber | Pages, forms, avatar rendering |
| API | Flask 3, Flask-JWT-Extended, Flask-Limiter | Auth, request validation, response shaping |
| Business Logic | Python (`ai/`, `backend/app/services/`) | NLP pipeline, gloss generation, dictionary matching |
| Data Access | SQLAlchemy ORM | Parameterized queries, no raw SQL |
| Data Storage | MySQL 8 (prod) / SQLite (dev) | Persistent state |
| Infrastructure | Docker, Docker Compose, Nginx | Containerization, reverse proxy, static serving |

## 3. Why This Stack

- **Flask over Django**: the API surface is a lean set of resource
  blueprints with no need for Django's admin/templating machinery; Flask's
  application-factory pattern made per-test app isolation (Module 10)
  straightforward.
- **React Three Fiber over vanilla Three.js**: declarative scene graph
  composition matches React's component model, and lets `HumanoidRig.jsx`
  build the entire rig from a JSON definition with plain JSX recursion
  rather than imperative `scene.add()` calls.
- **SQLAlchemy over raw SQL**: parameterized queries by default (a
  direct security requirement, see `SECURITY.md`), plus Flask-Migrate for
  schema evolution.
- **Hybrid rule-based + LLM gloss engine over LLM-only**: guarantees the
  system works fully offline / without an API key (a hard requirement for
  a demo-able final-year project), while still allowing an AI-assisted
  quality boost when available.
- **Custom primitive-geometry avatar over a downloaded 3D model**:
  guarantees zero external asset dependency — the avatar renders
  identically whether or not the deploying machine has internet access to
  a model repository.

## 4. Deployment Topology

See `docs/diagrams/deployment_diagram.md` for the full diagram. Summary:
three containers (`frontend` / nginx, `backend` / gunicorn, `db` / MySQL)
orchestrated by `docker-compose.yml`, with named volumes for MySQL data and
the HuggingFace model cache so both persist across container restarts.

## 5. Cross-Cutting Concerns

- **Security**: centralized in `backend/app/utils/security_headers.py`,
  `backend/app/utils/decorators.py` (RBAC), and `backend/app/utils/errors.py`
  (consistent error shape) — applied uniformly rather than per-route.
- **Logging**: `backend/app/utils/logging_config.py` routes both Flask's
  and the app's own logger through the same rotating-file + console handlers.
- **Configuration**: single source of truth in `backend/app/config/settings.py`,
  environment-variable driven, with `ProductionConfig.validate()` failing
  closed on insecure defaults.
