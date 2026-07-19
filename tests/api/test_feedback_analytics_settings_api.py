class TestFeedbackAPI:
    def test_submit_feedback(self, client, auth_headers, seeded_dictionary):
        create_resp = client.post("/api/translations", json={"input_text": "Hello"}, headers=auth_headers)
        translation_id = create_resp.get_json()["id"]

        resp = client.post("/api/feedback", json={
            "translation_id": translation_id, "is_correct": True, "comment": "Looks right",
        }, headers=auth_headers)
        assert resp.status_code == 201
        assert resp.get_json()["is_correct"] is True

    def test_list_feedback_for_translation(self, client, auth_headers, seeded_dictionary):
        create_resp = client.post("/api/translations", json={"input_text": "Hello"}, headers=auth_headers)
        translation_id = create_resp.get_json()["id"]
        client.post("/api/feedback", json={"translation_id": translation_id, "is_correct": False}, headers=auth_headers)

        resp = client.get(f"/api/feedback/translation/{translation_id}", headers=auth_headers)
        assert resp.status_code == 200
        assert len(resp.get_json()["items"]) == 1

    def test_non_admin_cannot_review_feedback(self, client, auth_headers, seeded_dictionary):
        create_resp = client.post("/api/translations", json={"input_text": "Hello"}, headers=auth_headers)
        translation_id = create_resp.get_json()["id"]
        fb_resp = client.post("/api/feedback", json={"translation_id": translation_id, "is_correct": True}, headers=auth_headers)
        feedback_id = fb_resp.get_json()["id"]

        resp = client.patch(f"/api/feedback/{feedback_id}/review", headers=auth_headers)
        assert resp.status_code == 403

    def test_admin_can_review_feedback(self, client, auth_headers, admin_auth_headers, seeded_dictionary):
        create_resp = client.post("/api/translations", json={"input_text": "Hello"}, headers=auth_headers)
        translation_id = create_resp.get_json()["id"]
        fb_resp = client.post("/api/feedback", json={"translation_id": translation_id, "is_correct": True}, headers=auth_headers)
        feedback_id = fb_resp.get_json()["id"]

        resp = client.patch(f"/api/feedback/{feedback_id}/review", headers=admin_auth_headers)
        assert resp.status_code == 200
        assert resp.get_json()["reviewed"] is True


class TestAnalyticsAPI:
    def test_personal_analytics_reflects_translations(self, client, auth_headers, seeded_dictionary):
        client.post("/api/translations", json={"input_text": "Hello"}, headers=auth_headers)
        client.post("/api/translations", json={"input_text": "I want water"}, headers=auth_headers)

        resp = client.get("/api/analytics/me", headers=auth_headers)
        assert resp.status_code == 200
        assert resp.get_json()["total_translations"] == 2

    def test_non_admin_cannot_access_global_analytics(self, client, auth_headers):
        resp = client.get("/api/analytics/global", headers=auth_headers)
        assert resp.status_code == 403

    def test_admin_can_access_global_analytics(self, client, admin_auth_headers):
        resp = client.get("/api/analytics/global", headers=admin_auth_headers)
        assert resp.status_code == 200
        assert "total_users" in resp.get_json()


class TestSettingsAPI:
    def test_get_settings_returns_defaults(self, client, auth_headers):
        resp = client.get("/api/settings", headers=auth_headers)
        assert resp.status_code == 200
        assert resp.get_json()["avatar_speed"] == 1.0

    def test_update_settings_persists(self, client, auth_headers):
        resp = client.patch("/api/settings", json={"avatar_speed": 1.75, "ui_theme": "dark"}, headers=auth_headers)
        assert resp.status_code == 200
        assert resp.get_json()["avatar_speed"] == 1.75
        assert resp.get_json()["ui_theme"] == "dark"

    def test_update_settings_rejects_out_of_range_speed(self, client, auth_headers):
        resp = client.patch("/api/settings", json={"avatar_speed": 10.0}, headers=auth_headers)
        assert resp.status_code == 400
