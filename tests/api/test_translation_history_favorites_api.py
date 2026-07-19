class TestTranslationAPI:
    def test_create_translation_requires_auth(self, client):
        resp = client.post("/api/translations", json={"input_text": "Hello"})
        assert resp.status_code == 401

    def test_create_translation_success(self, client, auth_headers, seeded_dictionary):
        resp = client.post("/api/translations", json={"input_text": "Where is the hospital?"}, headers=auth_headers)
        assert resp.status_code == 201
        body = resp.get_json()
        assert "HOSPITAL" in body["gloss_tokens"]
        assert body["gloss_source"] in ("rule_based", "hybrid", "llm_assisted")

    def test_create_translation_rejects_empty_input(self, client, auth_headers):
        resp = client.post("/api/translations", json={"input_text": ""}, headers=auth_headers)
        assert resp.status_code == 400

    def test_get_translation_owner_can_access(self, client, auth_headers, seeded_dictionary):
        create_resp = client.post("/api/translations", json={"input_text": "Hello"}, headers=auth_headers)
        translation_id = create_resp.get_json()["id"]
        get_resp = client.get(f"/api/translations/{translation_id}", headers=auth_headers)
        assert get_resp.status_code == 200

    def test_get_translation_other_user_forbidden(self, client, auth_headers, second_user_auth_headers, seeded_dictionary):
        create_resp = client.post("/api/translations", json={"input_text": "Hello"}, headers=auth_headers)
        translation_id = create_resp.get_json()["id"]
        get_resp = client.get(f"/api/translations/{translation_id}", headers=second_user_auth_headers)
        assert get_resp.status_code == 403


class TestHistoryAPI:
    def test_history_lists_only_own_translations(self, client, auth_headers, second_user_auth_headers, seeded_dictionary):
        client.post("/api/translations", json={"input_text": "Hello"}, headers=auth_headers)
        client.post("/api/translations", json={"input_text": "Hello"}, headers=second_user_auth_headers)

        resp = client.get("/api/history", headers=auth_headers)
        assert resp.status_code == 200
        assert resp.get_json()["meta"]["total_items"] == 1

    def test_history_search_filters_results(self, client, auth_headers, seeded_dictionary):
        client.post("/api/translations", json={"input_text": "Where is the hospital?"}, headers=auth_headers)
        client.post("/api/translations", json={"input_text": "I want water"}, headers=auth_headers)

        resp = client.get("/api/history?q=hospital", headers=auth_headers)
        items = resp.get_json()["items"]
        assert len(items) == 1
        assert "hospital" in items[0]["input_text"].lower()

    def test_delete_history_item(self, client, auth_headers, seeded_dictionary):
        create_resp = client.post("/api/translations", json={"input_text": "Hello"}, headers=auth_headers)
        translation_id = create_resp.get_json()["id"]
        del_resp = client.delete(f"/api/history/{translation_id}", headers=auth_headers)
        assert del_resp.status_code == 200
        get_resp = client.get(f"/api/translations/{translation_id}", headers=auth_headers)
        assert get_resp.status_code == 404


class TestFavoritesAPI:
    def test_add_and_list_favorite(self, client, auth_headers, seeded_dictionary):
        create_resp = client.post("/api/translations", json={"input_text": "Hello"}, headers=auth_headers)
        translation_id = create_resp.get_json()["id"]

        fav_resp = client.post("/api/favorites", json={"translation_id": translation_id}, headers=auth_headers)
        assert fav_resp.status_code == 201

        list_resp = client.get("/api/favorites", headers=auth_headers)
        assert list_resp.status_code == 200
        assert len(list_resp.get_json()["items"]) == 1

    def test_duplicate_favorite_returns_409(self, client, auth_headers, seeded_dictionary):
        create_resp = client.post("/api/translations", json={"input_text": "Hello"}, headers=auth_headers)
        translation_id = create_resp.get_json()["id"]
        client.post("/api/favorites", json={"translation_id": translation_id}, headers=auth_headers)
        dup_resp = client.post("/api/favorites", json={"translation_id": translation_id}, headers=auth_headers)
        assert dup_resp.status_code == 409

    def test_cannot_favorite_another_users_translation(self, client, auth_headers, second_user_auth_headers, seeded_dictionary):
        create_resp = client.post("/api/translations", json={"input_text": "Hello"}, headers=auth_headers)
        translation_id = create_resp.get_json()["id"]
        resp = client.post("/api/favorites", json={"translation_id": translation_id}, headers=second_user_auth_headers)
        assert resp.status_code == 403
