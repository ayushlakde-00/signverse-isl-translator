# Security

This document is both a checklist and an explanation of *why* — several
entries note a deliberate tradeoff rather than an oversight.

## Authentication & Session Security

| Control | Status | Notes |
|---|---|---|
| Password hashing | ✅ | bcrypt, cost factor 12 (`backend/app/models/user.py`) |
| JWT access + refresh tokens | ✅ | 30 min access / 7 day refresh by default (`.env.example`) |
| Real token revocation on logout | ✅ | `token_blocklist` table, checked on every request (Module 3) — not just client-side token deletion |
| Password strength requirement | ✅ | ≥8 chars, letter + number (`backend/app/utils/schemas.py`) |
| Brute-force login lockout | ✅ | 5 failed attempts → 15-minute lockout (`User.register_failed_login`, Module 9) |
| Rate limiting on auth endpoints | ✅ | Register: 10/hour, Login: 15/min (`backend/app/api/auth.py`) |
| Role-based access control | ✅ | JWT-embedded role claim, `admin_required` decorator, enforced on every admin/feedback-review/global-analytics route |

## Transport & Headers

| Control | Status | Notes |
|---|---|---|
| Security response headers | ✅ | `X-Content-Type-Options`, `X-Frame-Options`, `Referrer-Policy`, `Permissions-Policy`, `Content-Security-Policy` on every response (Module 9) |
| HSTS | ✅ | Enabled outside DEBUG/TESTING — no-op over plain HTTP in dev, active once behind TLS in prod |
| HTTPS enforcement | ⚠️ Deployment responsibility | Terminate TLS at the reverse proxy/load balancer (see `deployment/`) — the Flask app itself doesn't serve TLS directly, which is standard for a container behind nginx/a cloud LB |
| CORS | ✅ | Whitelist via `CORS_ORIGINS` env var, restricted methods/headers, `supports_credentials=False` |

## CSRF — why this API doesn't need traditional CSRF tokens

CSRF exploits **ambient credentials** — cookies the browser attaches
automatically to any request, same-origin or not. This API is **Bearer-token
only**: the frontend reads the JWT from `localStorage` and attaches it
explicitly via `Authorization: Bearer <token>` in JavaScript
(`frontend/src/services/apiClient.js`). A malicious third-party site cannot
make the browser attach that header on its own — there's no ambient
credential to ride. `supports_credentials: False` in the CORS config
confirms no cookie-based auth path exists.

**This tradeoff has a cost, noted honestly**: storing tokens in
`localStorage` (rather than an httpOnly cookie) means they're readable by
any JavaScript that runs on the page, so an XSS vulnerability would be able
to steal them. The mitigation is on the XSS side (see below), not CSRF
tokens — adding CSRF protection here would guard against an attack vector
this architecture doesn't have, while not addressing the one it does.
**If a future iteration moves refresh tokens to an httpOnly cookie**
(the more defense-in-depth option), CSRF tokens would need to be added
back at that point — noted here so it isn't forgotten.

## Input Handling & Injection

| Control | Status | Notes |
|---|---|---|
| SQL injection | ✅ | 100% SQLAlchemy ORM, zero raw string-interpolated SQL anywhere in the codebase |
| Request validation | ✅ | Every mutating endpoint validates via Marshmallow schemas (`backend/app/utils/schemas.py`) before touching the DB |
| XSS | ✅ | API returns JSON only, never renders HTML from user input; React escapes all rendered text by default — audited: zero uses of `dangerouslySetInnerHTML` in the frontend |
| Mass assignment | ✅ | Schemas explicitly whitelist fields (e.g. `AdminUserUpdateSchema` only allows `role`/`is_active`, not arbitrary User columns) |
| File upload | N/A | The app has no file upload surface, so path traversal / malicious upload risk doesn't apply |

## Data & Secrets

| Control | Status | Notes |
|---|---|---|
| Secrets in environment, not code | ✅ | `.env.example` + `ProductionConfig.validate()` refuses to boot on default `SECRET_KEY`/`JWT_SECRET_KEY` |
| `.env` excluded from version control | ✅ | `.gitignore` |
| Least-privilege DB user | ⚠️ Deployment responsibility | `docker-compose.yml`'s `isl_user` has full rights on its own database only — for production, further restrict to only the grants the app actually issues (no DDL) |
| Audit logging | ✅ | Every admin mutation (role change, dictionary edit, etc.) writes an `AuditLog` row with actor, action, target, and IP (Module 5) |
| PII minimization | ✅ | Only username/email/password-hash stored for identity; translation content is the user's own input, deletable via the History API (cascades correctly per Module 2's FK design) |

## Infrastructure

| Control | Status | Notes |
|---|---|---|
| Non-root container user (backend) | ✅ | `docker/Dockerfile.backend` creates and switches to an unprivileged `islapp` user (Module 9) |
| Non-root container user (frontend) | ✅ | `nginx:alpine`'s worker processes already drop to the `nginx` user by default |
| Dependency pinning | ✅ | Exact versions in `requirements.txt` and `frontend/package.json` |
| Dependency vulnerability scanning | ⚠️ Recommended, not automated here | Run `pip install pip-audit && pip-audit` and `npm audit` periodically / in CI (see `docs/manuals/`) |
| Rate limiting storage | ⚠️ Dev default | `memory://` in dev (per-process, resets on restart); production with multiple worker processes needs a shared backend — set `RATELIMIT_STORAGE_URI` to a Redis URL |

## OWASP Top 10 (2021) quick-reference

| Risk | Mitigation |
|---|---|
| A01 Broken Access Control | RBAC decorators, ownership checks on every translation/favorite/feedback endpoint (Module 5) |
| A02 Cryptographic Failures | bcrypt password hashing, JWT signed with a dedicated secret, HSTS in production |
| A03 Injection | ORM-only DB access, Marshmallow input validation |
| A04 Insecure Design | Rate limiting + lockout designed in from Module 3/9, not bolted on |
| A05 Security Misconfiguration | `ProductionConfig.validate()` fails closed on insecure defaults; security headers on every response |
| A07 Identification & Auth Failures | Bcrypt, JWT expiry + real revocation, brute-force lockout |
| A08 Software & Data Integrity | Pinned dependencies |
| A09 Logging & Monitoring Failures | Rotating file logs (Module 3) + audit log (Module 5) |

## What's intentionally out of scope for a final-year project

- Web Application Firewall (WAF) — deployment-platform concern, not app code
- DDoS protection — handled at the CDN/load-balancer layer in real deployments
- SOC2/compliance-grade audit trail retention policies
- Automated penetration testing — manual review only, documented here
