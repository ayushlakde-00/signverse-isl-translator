"""
Language detection: determines whether input text is English, Hindi, or
Marathi. langdetect returns ISO 639-1 codes ('en', 'hi', 'mr') directly for
these three, which is convenient since it matches our pipeline's language
codes exactly — no mapping table needed.

langdetect is probabilistic and unreliable on very short strings (e.g. a
single word), so short inputs get a script-based heuristic fallback instead
of trusting the statistical detector.
"""
import re
from langdetect import detect_langs, DetectorFactory, LangDetectException

# Deterministic results across runs (langdetect is seeded randomly by default).
DetectorFactory.seed = 0

SUPPORTED_LANGUAGES = ("en", "hi", "mr")

# Devanagari Unicode block — used by both Hindi and Marathi, so script alone
# can't fully disambiguate them, but it reliably rules out English.
DEVANAGARI_RANGE = re.compile(r"[\u0900-\u097F]")

# A handful of function words that differ between Hindi and Marathi, used
# only as a tie-breaker for short Devanagari text where langdetect is weak.
MARATHI_MARKERS = {"आहे", "आहेत", "तुम्ही", "मला", "आणि"}
HINDI_MARKERS = {"है", "हैं", "आप", "मुझे", "और"}


class LanguageDetectionResult:
    def __init__(self, language: str, confidence: float, method: str):
        self.language = language
        self.confidence = confidence
        self.method = method

    def to_dict(self):
        return {"language": self.language, "confidence": round(self.confidence, 3), "method": self.method}


def detect_language(text: str) -> LanguageDetectionResult:
    text = (text or "").strip()
    if not text:
        return LanguageDetectionResult("en", 0.0, "empty_input_default")

    has_devanagari = bool(DEVANAGARI_RANGE.search(text))
    word_count = len(text.split())

    # Short Devanagari text: statistical detection is unreliable, use marker words.
    if has_devanagari and word_count <= 4:
        tokens = set(text.split())
        if tokens & MARATHI_MARKERS:
            return LanguageDetectionResult("mr", 0.6, "marker_heuristic")
        if tokens & HINDI_MARKERS:
            return LanguageDetectionResult("hi", 0.6, "marker_heuristic")
        # Default to Hindi for ambiguous short Devanagari (larger speaker base / more common in this app's context).
        return LanguageDetectionResult("hi", 0.4, "script_default")

    if not has_devanagari:
        # Pure Latin script with no Devanagari present — treat as English
        # regardless of what langdetect guesses, since this app only needs
        # to distinguish en/hi/mr and stray misdetections (e.g. "no" -> Norwegian)
        # would otherwise misroute a valid English sentence.
        return LanguageDetectionResult("en", 0.9, "script_based")

    try:
        candidates = detect_langs(text)
    except LangDetectException:
        return LanguageDetectionResult("hi", 0.3, "detection_failed_default")

    for candidate in candidates:
        if candidate.lang in SUPPORTED_LANGUAGES:
            return LanguageDetectionResult(candidate.lang, candidate.prob, "statistical")

    # Devanagari script but langdetect guessed something outside our 3
    # supported languages (e.g. Nepali/Konkani share the script) — fall back
    # to Hindi as the most likely intended language for this app.
    return LanguageDetectionResult("hi", 0.35, "unsupported_language_fallback")
