"""
Entrypoint used by:
  - `flask run` / `flask db ...` CLI commands (via FLASK_APP=backend.wsgi:app)
  - gunicorn in docker/Dockerfile.backend (`gunicorn backend.wsgi:app`)
  - `python -m backend.wsgi` for quick local dev runs
"""
from backend.app import create_app

app = create_app()

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(__import__("os").environ.get("PORT", 5000)))
