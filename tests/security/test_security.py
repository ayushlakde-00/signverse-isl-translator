from backend.app.models import User


class TestLockoutSecurity:
    def test_account_locks_after_threshold_failed_logins(self, client, db):
        client.post("/api/auth/register", json={"username": "locktest", "email": "lt@x.com", "password": "Secret123"})

        for _ in range(User.LOCKOUT_THRESHOLD):
            resp = client.post("/api/auth/login", json={"identifier": "locktest", "password": "WrongPassword"})
            assert resp.status_code == 401

        # Even the CORRECT password should now be rejected because the account is locked.
        resp = client.post("/api/auth/login", json={"identifier": "locktest", "password": "Secret123"})
        assert resp.status_code == 401
        assert "locked" in resp.get_json()["error"]["message"].lower()

    def test_unrelated_account_unaffected_by_another_accounts_lockout(self, client):
        client.post("/api/auth/register", json={"username": "victim", "email": "v@x.com", "password": "Secret123"})
        client.post("/api/auth/register", json={"username": "bystander", "email": "b@x.com", "password": "Secret123"})

        for _ in range(User.LOCKOUT_THRESHOLD):
            client.post("/api/auth/login", json={"identifier": "victim", "password": "WrongPassword"})

        resp = client.post("/api/auth/login", json={"identifier": "bystander", "password": "Secret123"})
        assert resp.status_code == 200


class TestRBACBypassAttempts:
    def test_regular_user_cannot_call_admin_endpoints_directly(self, client, auth_headers):
        endpoints = [
            ("GET", "/api/admin/users"),
            ("GET", "/api/admin/audit-logs"),
            ("GET", "/api/admin/dictionary"),
            ("GET", "/api/analytics/global"),
        ]
        for method, url in endpoints:
            resp = client.open(url, method=method, headers=auth_headers)
            assert resp.status_code == 403, f"{method} {url} should be forbidden for a non-admin"

    def test_missing_token_rejected_on_protected_routes(self, client):
        resp = client.get("/api/history")
        assert resp.status_code == 401

    def test_malformed_token_rejected(self, client):
        resp = client.get("/api/auth/me", headers={"Authorization": "Bearer not-a-real-token"})
        assert resp.status_code == 422  # invalid_token_loader response

    def test_user_cannot_access_another_users_translation(self, client, auth_headers, second_user_auth_headers, seeded_dictionary):
        create_resp = client.post("/api/translations", json={"input_text": "Hello"}, headers=auth_headers)
        translation_id = create_resp.get_json()["id"]
        resp = client.delete(f"/api/history/{translation_id}", headers=second_user_auth_headers)
        assert resp.status_code == 403


class TestSecurityHeaders:
    def test_security_headers_present_on_every_response(self, client):
        resp = client.get("/api/health")
        assert resp.headers.get("X-Content-Type-Options") == "nosniff"
        assert resp.headers.get("X-Frame-Options") == "DENY"
        assert resp.headers.get("Content-Security-Policy") is not None

    def test_security_headers_present_on_error_responses_too(self, client):
        resp = client.get("/api/nonexistent-route")
        assert resp.status_code == 404
        assert resp.headers.get("X-Content-Type-Options") == "nosniff"


class TestInjectionResistance:
    def test_sql_injection_payload_in_username_is_treated_as_literal_string(self, client):
        # A payload that would be dangerous if string-concatenated into SQL;
        # with the ORM's parameterized queries it should just fail normal
        # validation (invalid username charset) rather than executing anything.
        resp = client.post("/api/auth/register", json={
            "username": "'; DROP TABLE users; --", "email": "sqltest@x.com", "password": "Secret123",
        })
        assert resp.status_code == 400  # rejected by username charset validation, not a 500

    def test_sql_injection_in_search_query_returns_safely(self, client, auth_headers, seeded_dictionary):
        client.post("/api/translations", json={"input_text": "Hello"}, headers=auth_headers)
        resp = client.get("/api/history?q=' OR '1'='1", headers=auth_headers)
        # Should behave like a normal (non-matching) search, not error or leak all rows.
        assert resp.status_code == 200

    def test_xss_payload_in_feedback_comment_stored_and_returned_verbatim_as_data(self, client, auth_headers, seeded_dictionary):
        # The API's job is to store/return this as inert JSON string data;
        # it's the frontend's job (React auto-escaping, audited in Module 9)
        # to never render it as HTML. Confirm the API doesn't choke on it.
        create_resp = client.post("/api/translations", json={"input_text": "Hello"}, headers=auth_headers)
        translation_id = create_resp.get_json()["id"]
        payload = "<script>alert(1)</script>"
        resp = client.post("/api/feedback", json={
            "translation_id": translation_id, "comment": payload,
        }, headers=auth_headers)
        assert resp.status_code == 201
        assert resp.get_json()["comment"] == payload  # stored as literal data, not executed
