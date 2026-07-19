class TestAdminAPI:
    def test_non_admin_cannot_list_users(self, client, auth_headers):
        resp = client.get("/api/admin/users", headers=auth_headers)
        assert resp.status_code == 403

    def test_admin_can_list_users(self, client, admin_auth_headers):
        resp = client.get("/api/admin/users", headers=admin_auth_headers)
        assert resp.status_code == 200

    def test_admin_can_promote_user_and_it_is_audit_logged(self, client, auth_headers, admin_auth_headers):
        me_resp = client.get("/api/auth/me", headers=auth_headers)
        user_id = me_resp.get_json()["id"]

        resp = client.patch(f"/api/admin/users/{user_id}", json={"role": "admin"}, headers=admin_auth_headers)
        assert resp.status_code == 200
        assert resp.get_json()["role"] == "admin"

        audit_resp = client.get("/api/admin/audit-logs", headers=admin_auth_headers)
        actions = [log["action"] for log in audit_resp.get_json()["items"]]
        assert "user.updated" in actions

    def test_admin_dictionary_crud(self, client, admin_auth_headers, seeded_dictionary):
        # Need a real animation_clip_id — fetch one from the seeded dictionary via list endpoint.
        list_resp = client.get("/api/admin/dictionary", headers=admin_auth_headers)
        existing_clip_id = list_resp.get_json()["items"][0]["animation_clip_id"]

        create_resp = client.post("/api/admin/dictionary", json={
            "gloss_token": "TESTWORD", "category": "greeting", "animation_clip_id": existing_clip_id,
        }, headers=admin_auth_headers)
        assert create_resp.status_code == 201
        entry_id = create_resp.get_json()["id"]

        update_resp = client.patch(f"/api/admin/dictionary/{entry_id}", json={"description": "updated"}, headers=admin_auth_headers)
        assert update_resp.status_code == 200
        assert update_resp.get_json()["description"] == "updated"

        delete_resp = client.delete(f"/api/admin/dictionary/{entry_id}", headers=admin_auth_headers)
        assert delete_resp.status_code == 200

    def test_admin_dictionary_rejects_duplicate_gloss_token(self, client, admin_auth_headers, seeded_dictionary):
        list_resp = client.get("/api/admin/dictionary", headers=admin_auth_headers)
        existing_token = list_resp.get_json()["items"][0]["gloss_token"]
        existing_clip_id = list_resp.get_json()["items"][0]["animation_clip_id"]

        resp = client.post("/api/admin/dictionary", json={
            "gloss_token": existing_token, "category": "greeting", "animation_clip_id": existing_clip_id,
        }, headers=admin_auth_headers)
        assert resp.status_code == 409
