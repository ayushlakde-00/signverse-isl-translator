from backend.app.services.translation_pipeline import run_translation_pipeline


class TestTranslationPipelineIntegration:
    def test_full_sentence_matches_dictionary_with_high_confidence(self, app, seeded_dictionary):
        result = run_translation_pipeline("Where is the hospital?").to_dict()
        assert result["input_language"] == "en"
        assert "HOSPITAL" in result["gloss_tokens"]
        assert "WHERE" in result["gloss_tokens"]
        assert result["unknown_words"] == []
        assert result["confidence_score"] > 0.8

    def test_unknown_word_falls_back_to_fingerspelling_and_lowers_confidence(self, app, seeded_dictionary):
        result = run_translation_pipeline("Clinic").to_dict()
        assert "CLINIC" in result["unknown_words"]
        # Fingerspelling produces animation entries even for an unmatched word.
        assert len(result["animation_sequence"]) > 0
        assert all(entry["gloss_token"].startswith("FS:") for entry in result["animation_sequence"])

    def test_confidence_reflects_dictionary_coverage(self, app, seeded_dictionary):
        full_match = run_translation_pipeline("I want water").to_dict()
        no_match = run_translation_pipeline("Xyzabc").to_dict()
        assert full_match["confidence_score"] > no_match["confidence_score"]

    def test_pipeline_returns_processing_time(self, app, seeded_dictionary):
        result = run_translation_pipeline("Hello").to_dict()
        assert result["processing_time_ms"] >= 0
