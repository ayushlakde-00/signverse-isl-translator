from backend.app.services.dictionary_service import match_gloss_to_animations


class TestDictionaryService:
    def test_exact_match(self, app, seeded_dictionary):
        result = match_gloss_to_animations(["HOSPITAL"])
        assert result.matched_tokens == ["HOSPITAL"]
        assert result.unknown_tokens == []
        assert result.match_ratio == 1.0

    def test_synonym_match(self, app, seeded_dictionary):
        result = match_gloss_to_animations(["HI"])  # synonym of HELLO
        assert "HI" in result.matched_tokens
        assert result.unknown_tokens == []

    def test_unknown_token_fingerspelled(self, app, seeded_dictionary):
        result = match_gloss_to_animations(["WIN"])  # W,I,N all seeded as alphabet letters
        assert "WIN" in result.unknown_tokens
        assert len(result.animation_sequence) == 3  # one entry per letter

    def test_mixed_known_and_unknown_tokens(self, app, seeded_dictionary):
        result = match_gloss_to_animations(["HOSPITAL", "XYZ"])
        assert "HOSPITAL" in result.matched_tokens
        assert "XYZ" in result.unknown_tokens
        assert 0.0 < result.match_ratio < 1.0

    def test_empty_gloss_returns_empty_result(self, app, seeded_dictionary):
        result = match_gloss_to_animations([])
        assert result.matched_tokens == []
        assert result.match_ratio == 1.0
