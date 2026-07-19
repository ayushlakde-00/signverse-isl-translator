class TestAuthAPI:
    def test_register_returns_tokens_and_user(self, client):
        resp = client.post("/api/auth/register", json={
            "username": "newuser", "email": "new@example.com", "password": "Secret123",
        })
        assert resp.status_code == 201
        body = resp.get_json()
        assert "access_token" in body and "refresh_token" in body
        assert body["user"]["username"] == "newuser"

    def test_register_duplicate_username_returns_409(self, client):
        client.post("/api/auth/register", json={"username": "dup", "email": "a@x.com", "password": "Secret123"})
        resp = client.post("/api/auth/register", json={"username": "dup", "email": "b@x.com", "password": "Secret123"})
        assert resp.status_code == 409

    def test_register_weak_password_returns_400(self, client):
        resp = client.post("/api/auth/register", json={"username": "weak", "email": "w@x.com", "password": "abc"})
        assert resp.status_code == 400

    def test_login_with_wrong_password_returns_401(self, client):
        client.post("/api/auth/register", json={"username": "loginer", "email": "l@x.com", "password": "Secret123"})
        resp = client.post("/api/auth/login", json={"identifier": "loginer", "password": "WrongPass"})
        assert resp.status_code == 401

    def test_me_requires_authentication(self, client):
        resp = client.get("/api/auth/me")
        assert resp.status_code == 401

    def test_me_returns_current_user(self, client, auth_headers):
        resp = client.get("/api/auth/me", headers=auth_headers)
        assert resp.status_code == 200
        assert resp.get_json()["username"] == "alice"

    def test_logout_revokes_token(self, client, auth_headers):
        resp = client.post("/api/auth/logout", headers=auth_headers)
        assert resp.status_code == 200
        # Reusing the same access token should now fail.
        resp2 = client.get("/api/auth/me", headers=auth_headers)
        assert resp2.status_code == 401
