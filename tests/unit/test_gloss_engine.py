import os
from ai.gloss import engine
from ai.gloss.llm_assisted import LLMGlossResult


class TestHybridGlossEngine:
    def setup_method(self):
        os.environ.pop("ANTHROPIC_API_KEY", None)

    def test_no_api_key_uses_rule_based_only(self):
        result = engine.generate_gloss("Where is the hospital?")
        assert result.source == "rule_based"
        assert "no ANTHROPIC_API_KEY" in result.notes[-1]

    def test_llm_agreement_boosts_confidence_and_uses_hybrid_source(self, monkeypatch):
        os.environ["ANTHROPIC_API_KEY"] = "fake-for-test"
        rule_result = engine.generate_rule_based_gloss("Where is the hospital?")
        monkeypatch.setattr(
            engine, "generate_llm_gloss",
            lambda text, model="x": LLMGlossResult(rule_result.tokens, 0.9, "agrees"),
        )
        result = engine.generate_gloss("Where is the hospital?")
        assert result.source == "hybrid"
        assert result.confidence >= rule_result.base_confidence

    def test_llm_disagreement_with_high_confidence_uses_llm(self, monkeypatch):
        os.environ["ANTHROPIC_API_KEY"] = "fake-for-test"
        monkeypatch.setattr(
            engine, "generate_llm_gloss",
            lambda text, model="x": LLMGlossResult(["CLINIC", "LOCATION", "ASK"], 0.85, "disagrees confidently"),
        )
        result = engine.generate_gloss("Where is the hospital?")
        assert result.source == "llm_assisted"
        assert result.tokens == ["CLINIC", "LOCATION", "ASK"]

    def test_llm_disagreement_with_low_confidence_falls_back_to_rule_based(self, monkeypatch):
        """This is the spec's explicit requirement: low-confidence AI gloss
        must automatically fall back to the rule-based engine."""
        os.environ["ANTHROPIC_API_KEY"] = "fake-for-test"
        rule_result = engine.generate_rule_based_gloss("Where is the hospital?")
        monkeypatch.setattr(
            engine, "generate_llm_gloss",
            lambda text, model="x": LLMGlossResult(["CLINIC", "LOCATION", "ASK"], 0.3, "disagrees, unsure"),
        )
        result = engine.generate_gloss("Where is the hospital?")
        assert result.source == "rule_based"
        assert result.tokens == rule_result.tokens

    def test_llm_call_failure_falls_back_to_rule_based(self, monkeypatch):
        os.environ["ANTHROPIC_API_KEY"] = "fake-for-test"
        monkeypatch.setattr(engine, "generate_llm_gloss", lambda text, model="x": None)
        result = engine.generate_gloss("Where is the hospital?")
        assert result.source == "rule_based"
        assert "LLM-assisted call failed" in result.notes[-1]

    def teardown_method(self):
        os.environ.pop("ANTHROPIC_API_KEY", None)
