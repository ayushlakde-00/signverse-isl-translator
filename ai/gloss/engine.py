"""
Hybrid gloss engine: orchestrates the rule-based engine (always runs) and
the LLM-assisted engine (runs only if ANTHROPIC_API_KEY is set), scores
both, and picks/blends a final result.

Decision logic:
  - LLM unavailable (no key, or the call failed)  -> use rule-based, confidence = its own score.
  - LLM available and broadly agrees with rule-based (high token overlap)
    -> "hybrid" result: rule-based token order (grammatically validated)
       with confidence boosted by the agreement.
  - LLM available but disagrees significantly, and its self-reported
    confidence clears GLOSS_CONFIDENCE_THRESHOLD -> use the LLM's gloss
    ("llm_assisted"), since it may have caught something the fixed rules missed.
  - LLM available, disagrees, and its confidence is BELOW threshold
    -> automatic fallback to rule-based (the spec's explicit requirement:
       "if AI-generated gloss confidence is low, automatically use the
       rule-based gloss generator").
"""
import os
from ai.gloss.rule_based import generate_rule_based_gloss
from ai.gloss.llm_assisted import generate_llm_gloss, is_llm_gloss_available


def _token_overlap_ratio(tokens_a: list, tokens_b: list) -> float:
    if not tokens_a and not tokens_b:
        return 1.0
    if not tokens_a or not tokens_b:
        return 0.0
    set_a, set_b = set(tokens_a), set(tokens_b)
    intersection = len(set_a & set_b)
    union = len(set_a | set_b)
    return intersection / union if union else 0.0


class HybridGlossResult:
    def __init__(self, tokens, source, confidence, notes, rule_based_result=None, llm_result=None):
        self.tokens = tokens
        self.source = source
        self.confidence = confidence
        self.notes = notes
        self.rule_based_result = rule_based_result
        self.llm_result = llm_result

    def to_dict(self):
        return {
            "gloss_tokens": self.tokens,
            "gloss_text": " ".join(self.tokens),
            "gloss_source": self.source,
            "confidence_score": round(self.confidence, 3),
            "notes": self.notes,
            "rule_based_candidate": self.rule_based_result.to_dict() if self.rule_based_result else None,
            "llm_candidate": self.llm_result.to_dict() if self.llm_result else None,
        }


def generate_gloss(english_text: str, confidence_threshold: float = None) -> HybridGlossResult:
    threshold = confidence_threshold if confidence_threshold is not None else float(
        os.environ.get("GLOSS_CONFIDENCE_THRESHOLD", 0.65)
    )

    rule_result = generate_rule_based_gloss(english_text)
    notes = list(rule_result.notes)

    if not is_llm_gloss_available():
        notes.append("LLM-assisted path inactive (no ANTHROPIC_API_KEY configured); using rule-based engine only.")
        return HybridGlossResult(
            rule_result.tokens, "rule_based", rule_result.base_confidence, notes,
            rule_based_result=rule_result, llm_result=None,
        )

    llm_result = generate_llm_gloss(english_text)

    if llm_result is None:
        notes.append("LLM-assisted call failed at runtime; automatically fell back to rule-based engine.")
        return HybridGlossResult(
            rule_result.tokens, "rule_based", rule_result.base_confidence, notes,
            rule_based_result=rule_result, llm_result=None,
        )

    overlap = _token_overlap_ratio(rule_result.tokens, llm_result.tokens)

    if overlap >= 0.6:
        # Strong agreement: trust the deterministic rule-based ordering,
        # boost confidence since an independent method concurs.
        blended_confidence = min(0.99, rule_result.base_confidence + 0.15 * overlap)
        notes.append(f"Rule-based and LLM-assisted gloss agree (token overlap={overlap:.2f}); confidence boosted.")
        return HybridGlossResult(
            rule_result.tokens, "hybrid", blended_confidence, notes,
            rule_based_result=rule_result, llm_result=llm_result,
        )

    if llm_result.confidence >= threshold:
        notes.append(
            f"Rule-based and LLM-assisted gloss diverge (overlap={overlap:.2f}); "
            f"LLM confidence ({llm_result.confidence:.2f}) meets threshold ({threshold}), using LLM gloss."
        )
        return HybridGlossResult(
            llm_result.tokens, "llm_assisted", llm_result.confidence, notes,
            rule_based_result=rule_result, llm_result=llm_result,
        )

    notes.append(
        f"Rule-based and LLM-assisted gloss diverge (overlap={overlap:.2f}); "
        f"LLM confidence ({llm_result.confidence:.2f}) below threshold ({threshold}), "
        f"automatically falling back to rule-based gloss."
    )
    return HybridGlossResult(
        rule_result.tokens, "rule_based", rule_result.base_confidence, notes,
        rule_based_result=rule_result, llm_result=llm_result,
    )
