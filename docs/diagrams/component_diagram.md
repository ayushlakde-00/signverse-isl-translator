# Component Diagram

```mermaid
flowchart TB
    subgraph FE["Frontend Components"]
        Pages["pages/<br/>(12 route components)"]
        Comp["components/<br/>(Navbar, guards, modals)"]
        Avatar["avatar/<br/>(rig, engine, controls)"]
        Svc["services/<br/>(8 API client wrappers)"]
        Ctx["context/<br/>(auth, theme, avatar store)"]
        Pages --> Comp
        Pages --> Avatar
        Pages --> Svc
        Pages --> Ctx
        Avatar --> Ctx
    end

    subgraph BE["Backend Components"]
        Blueprints["api/<br/>(7 blueprints)"]
        Services["services/<br/>(pipeline, dictionary)"]
        Models["models/<br/>(9 SQLAlchemy models)"]
        Utils["utils/<br/>(errors, schemas, decorators, security)"]
        Blueprints --> Services
        Blueprints --> Models
        Blueprints --> Utils
        Services --> Models
    end

    subgraph AIC["AI Components"]
        NLPPkg["nlp/<br/>(detect, translate, correct, parse)"]
        GlossPkg["gloss/<br/>(rule-based, LLM, hybrid engine)"]
        GlossPkg --> NLPPkg
    end

    Svc -- "HTTPS/JSON" --> Blueprints
    Services --> AIC

    style FE fill:#eef4ff,stroke:#3660f0
    style BE fill:#f0f9f4,stroke:#2f9e44
    style AIC fill:#fff4e6,stroke:#e8590c
```
