"""
LLM-assisted ISL gloss generation.

This is the OPTIONAL half of the hybrid engine. It only activates when
ANTHROPIC_API_KEY is set in the environment (see .env.example); if it's
blank, `generate_llm_gloss()` returns None immediately and the hybrid
orchestrator (ai/gloss/engine.py) runs on the rule-based engine alone —
the system is fully functional either way.

We ask the model to return strict JSON (gloss tokens + its own confidence
estimate + reasoning) rather than free text, so the confidence scorer can
parse it reliably.
"""
import json
import logging
import os

logger = logging.getLogger("isl_translator")

SYSTEM_PROMPT = """You are an expert Indian Sign Language (ISL) linguist. \
Convert the given English sentence into ISL gloss notation.

ISL gloss rules to follow:
- Use UPPERCASE tokens for each sign, base/lemma form only (no tense, no plurals).
- ISL is predominantly SOV (Subject-Object-Verb), not English SVO.
- Drop articles (a/an/the) and the copula "be" as a linking verb.
- WH-question words (WHERE/WHAT/WHO/WHEN/WHY/HOW) go at the END of the sentence.
- Yes/no questions end with a Q marker token (represents a non-manual raised-eyebrow marker).
- Negation ("not") is a NOT token placed AFTER the verb.
- Time expressions move to the FRONT of the sentence.
- Pronouns: I/me/my -> I-ME, you/your -> YOU, he/she/him/her -> HE-SHE, we/us/our -> WE-US, they/them -> THEY.

Respond with ONLY a JSON object, no markdown fences, no preamble, in exactly this shape:
{"gloss_tokens": ["TOKEN1", "TOKEN2", ...], "confidence": 0.0-1.0, "reasoning": "one short sentence"}
"""


class LLMGlossResult:
    def __init__(self, tokens: list, confidence: float, reasoning: str):
        self.tokens = tokens
        self.confidence = confidence
        self.reasoning = reasoning

    def to_dict(self):
        return {
            "gloss_tokens": self.tokens,
            "gloss_text": " ".join(self.tokens),
            "source": "llm_assisted",
            "confidence": round(self.confidence, 3),
            "reasoning": self.reasoning,
        }


def is_llm_gloss_available() -> bool:
    return bool(os.environ.get("ANTHROPIC_API_KEY", "").strip())


def generate_llm_gloss(english_text: str, model: str = "claude-sonnet-5") -> "LLMGlossResult | None":
    """
    Returns None (not an exception) whenever the LLM path can't run — missing
    key, network error, malformed response — so callers always have a clean
    fallback-to-rule-based path rather than a try/except at every call site.
    """
    api_key = os.environ.get("ANTHROPIC_API_KEY", "").strip()
    if not api_key:
        return None
    if not english_text or not english_text.strip():
        return None

    try:
        import anthropic

        client = anthropic.Anthropic(api_key=api_key)
        response = client.messages.create(
            model=model,
            max_tokens=300,
            system=SYSTEM_PROMPT,
            messages=[{"role": "user", "content": english_text}],
        )
        raw_text = "".join(
            block.text for block in response.content if getattr(block, "type", None) == "text"
        ).strip()

        # Defensive: strip markdown fences if the model adds them despite instructions.
        if raw_text.startswith("```"):
            raw_text = raw_text.strip("`")
            raw_text = raw_text.split("\n", 1)[-1] if raw_text.lower().startswith("json") else raw_text

        parsed = json.loads(raw_text)
        tokens = [str(tok).upper() for tok in parsed.get("gloss_tokens", [])]
        confidence = float(parsed.get("confidence", 0.5))
        reasoning = str(parsed.get("reasoning", ""))

        return LLMGlossResult(tokens, confidence, reasoning)

    except Exception as exc:
        logger.warning("LLM-assisted gloss generation failed, falling back to rule-based only: %s", exc)
        return None
