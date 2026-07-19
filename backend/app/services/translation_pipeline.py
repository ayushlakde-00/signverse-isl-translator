"""
Full translation pipeline orchestrator — the single function Module 5's
Translation API calls. Ties together every stage described in the project
spec, in order:

    Input -> Language Detection -> (Hindi/Marathi -> English translation)
    -> Spell/Grammar Correction -> Hybrid Gloss Generation (rule-based +
    LLM-assisted + confidence) -> Sign Dictionary Matching (+ fingerspelling
    fallback) -> Animation Sequence -> final confidence calculation.

Returns a plain dict ready to either be persisted as a Translation row
(Module 5) or returned directly from an API response.
"""
import logging
import time

from ai.nlp.language_detection import detect_language
from ai.nlp.translation import translate_to_english, TranslationUnavailableError
from ai.nlp.text_correction import normalize_text
from ai.gloss.engine import generate_gloss
from backend.app.services.dictionary_service import match_gloss_to_animations

logger = logging.getLogger("isl_translator")


class PipelineResult:
    def __init__(self, **kwargs):
        self.__dict__.update(kwargs)

    def to_dict(self):
        return dict(self.__dict__)


def run_translation_pipeline(input_text: str) -> PipelineResult:
    start_time = time.perf_counter()

    # Stage 1-2: language detection
    detection = detect_language(input_text)
    input_language = detection.language

    # Stage 3: Hindi/Marathi -> English (no-op for English input)
    translation_warning = None
    try:
        english_text = translate_to_english(input_text, input_language)
    except TranslationUnavailableError as exc:
        logger.error("Translation stage failed, proceeding with original text: %s", exc)
        english_text = input_text
        translation_warning = str(exc)

    # Stage 4-6: spell + grammar correction, only meaningful for English text
    normalized_text = normalize_text(english_text, apply_spellcheck=True, apply_grammar=True)

    # Stage 7-11: hybrid gloss generation (tokenize/POS/dep-parse/NER/lemmatize
    # happen internally inside the rule-based engine via ai/nlp/linguistic_pipeline)
    gloss_result = generate_gloss(normalized_text)

    # Stage 12: sign dictionary matching + fingerspelling fallback
    match_result = match_gloss_to_animations(gloss_result.tokens)

    # Stage 13-14: animation sequence already built by match_gloss_to_animations;
    # blending parameters (blend_ms) are embedded per-entry for the frontend to consume.

    # Final confidence: combine gloss-engine confidence with dictionary
    # match ratio, since a gloss the dictionary can't render is less useful
    # even if the linguistic gloss itself was confidently generated.
    final_confidence = round(
        0.7 * gloss_result.confidence + 0.3 * match_result.match_ratio, 3
    )

    processing_time_ms = int((time.perf_counter() - start_time) * 1000)

    return PipelineResult(
        input_text=input_text,
        input_language=input_language,
        language_detection_confidence=detection.confidence,
        english_text=normalized_text,
        gloss_text=" ".join(gloss_result.tokens),
        gloss_tokens=gloss_result.tokens,
        gloss_source=gloss_result.source,
        gloss_engine_confidence=gloss_result.confidence,
        unknown_words=match_result.unknown_tokens,
        dictionary_match_ratio=match_result.match_ratio,
        animation_sequence=match_result.animation_sequence,
        confidence_score=final_confidence,
        processing_time_ms=processing_time_ms,
        pipeline_notes=gloss_result.notes + (
            [f"Translation warning: {translation_warning}"] if translation_warning else []
        ),
    )
