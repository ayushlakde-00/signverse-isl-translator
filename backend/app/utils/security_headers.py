"""
Security response headers, applied to every response. Implemented as a
plain after_request hook (no flask-talisman dependency) so behavior is
explicit and auditable in one place.

Covers the OWASP-recommended baseline:
  - X-Content-Type-Options: stops browsers MIME-sniffing responses into
    executing as something other than declared (mitigates some XSS vectors).
  - X-Frame-Options: blocks the API/any HTML it might ever serve from being
    framed (clickjacking).
  - Strict-Transport-Security: forces HTTPS on repeat visits once the app
    is served over TLS (no-op harmless over plain HTTP in dev).
  - Content-Security-Policy: conservative default since this is a JSON API,
    not an HTML-rendering surface.
  - Referrer-Policy / Permissions-Policy: reduce information leakage.
"""


def register_security_headers(app):

    @app.after_request
    def add_security_headers(response):
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["X-Frame-Options"] = "DENY"
        response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
        response.headers["Permissions-Policy"] = "geolocation=(), microphone=(), camera=()"
        response.headers["Content-Security-Policy"] = "default-src 'none'; frame-ancestors 'none'"
        if not app.config.get("DEBUG") and not app.config.get("TESTING"):
            response.headers["Strict-Transport-Security"] = "max-age=31536000; includeSubDomains"
        # Explicitly NOT setting Access-Control-Allow-Credentials — this API
        # is Bearer-token only (see SECURITY.md "CSRF" section for why).
        return response
