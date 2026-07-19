"""
Shared pytest fixtures for the entire backend test suite. Every test file
under tests/unit, tests/integration, tests/api, and tests/security can use
these without re-declaring app/db/client setup.
"""
import os
import sys

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
os.environ.setdefault("FLASK_ENV", "testing")
os.environ.pop("ANTHROPIC_API_KEY", None)  # tests run the rule-based gloss path deterministically

import pytest

from backend.app import create_app
from backend.app.extensions import db as _db
from backend.app.models import User, AnimationClip, SignDictionaryEntry


@pytest.fixture()
def app():
    application = create_app("testing")
    with application.app_context():
        _db.create_all()
        yield application
        _db.session.remove()
        _db.drop_all()


@pytest.fixture()
def client(app):
    return app.test_client()


@pytest.fixture()
def db(app):
    return _db


@pytest.fixture()
def seeded_dictionary(db):
    """Seeds a small but representative sign dictionary + animation clips,
    mirroring database/seed_data.sql closely enough for pipeline tests."""
    def add(name, token, category, synonyms=None):
        clip = AnimationClip(name=name, duration_ms=800, keyframe_data={"bones": {}})
        db.session.add(clip)
        db.session.flush()
        entry = SignDictionaryEntry(
            gloss_token=token, category=category, animation_clip_id=clip.id, synonyms=synonyms or [],
        )
        db.session.add(entry)
        return entry

    add("CLIP_HOSPITAL", "HOSPITAL", "healthcare")
    add("CLIP_WHERE", "WHERE", "question")
    add("CLIP_WANT", "WANT", "daily_conversation")
    add("CLIP_WATER", "WATER", "food")
    add("CLIP_I_ME", "I-ME", "daily_conversation")
    add("CLIP_HELLO", "HELLO", "greeting", synonyms=["HI"])
    for letter in "CLINWH":
        add(f"CLIP_ALPHA_{letter}", letter, "alphabet")
    db.session.commit()


def _register_and_login(client, username="testuser", email=None, password="Secret123", role=None, db=None):
    email = email or f"{username}@example.com"
    resp = client.post("/api/auth/register", json={"username": username, "email": email, "password": password})
    assert resp.status_code == 201, resp.get_json()
    tokens = resp.get_json()

    if role and role != "user":
        user = db.session.query(User).filter_by(username=username).first()
        user.role = role
        db.session.commit()
        # Re-login so the JWT's embedded role claim reflects the change.
        resp = client.post("/api/auth/login", json={"identifier": username, "password": password})
        tokens = resp.get_json()

    return tokens


@pytest.fixture()
def auth_headers(client):
    tokens = _register_and_login(client, username="alice")
    return {"Authorization": f"Bearer {tokens['access_token']}"}


@pytest.fixture()
def second_user_auth_headers(client):
    tokens = _register_and_login(client, username="bob")
    return {"Authorization": f"Bearer {tokens['access_token']}"}


@pytest.fixture()
def admin_auth_headers(client, db):
    tokens = _register_and_login(client, username="admin1", role="admin", db=db)
    return {"Authorization": f"Bearer {tokens['access_token']}"}
