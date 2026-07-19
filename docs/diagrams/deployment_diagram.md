# Deployment Diagram

```mermaid
flowchart TB
    subgraph HostMachine["Host / Cloud VM (Docker Engine)"]
        subgraph FrontendContainer["Container: isl-frontend"]
            Nginx["nginx:alpine<br/>serves React build,<br/>proxies /api/* to backend"]
        end

        subgraph BackendContainer["Container: isl-backend"]
            Gunicorn["Gunicorn (2 workers)<br/>Flask app<br/>runs as non-root 'islapp' user"]
        end

        subgraph DBContainer["Container: isl-db"]
            MySQL["MySQL 8.4"]
        end

        subgraph Volumes["Named Volumes"]
            V1[("mysql_data")]
            V2[("ai_models_cache<br/>HuggingFace MarianMT")]
            V3[("backend_instance")]
        end

        Nginx -- "isl-network (bridge)" --> Gunicorn
        Gunicorn -- "isl-network (bridge)" --> MySQL
        MySQL --- V1
        Gunicorn --- V2
        Gunicorn --- V3
    end

    Browser["User's Browser"] -- "HTTPS :443<br/>(TLS terminated by<br/>reverse proxy/LB in front of this host)" --> Nginx

    Gunicorn -. "optional, if configured" .-> Anthropic["api.anthropic.com"]
    Gunicorn -. "first run only" .-> HFHub["huggingface.co"]
```

Orchestrated by `docker-compose.yml` (production, MySQL) or
`docker-compose.yml` + `docker-compose.dev.yml` (local dev, SQLite,
no `db` container). See `deployment/` for cloud-specific variants
(Render, Railway, Vercel).
