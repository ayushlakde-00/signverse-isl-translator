"""
Hindi/Marathi -> English translation via local HuggingFace MarianMT models.

Models are loaded LAZILY (only on first actual translation request, not at
import time) and cached in a module-level dict for the lifetime of the
process, since loading a MarianMT model + tokenizer takes a few seconds and
~300MB of memory — you don't want that happening on every request or twice
in the same process.

NOTE FOR DEPLOYMENT: the first request in each language will trigger a
one-time download of the model weights from HuggingFace Hub, cached to
disk under HF_HOME (see .env.example) so subsequent runs are fully offline.
This download requires internet access from wherever the backend runs.
"""
import logging
import os

logger = logging.getLogger("isl_translator")

_MODEL_CACHE = {}

MODEL_NAMES = {
    "hi": os.environ.get("TRANSLATION_MODEL_HI_EN", "Helsinki-NLP/opus-mt-hi-en"),
    "mr": os.environ.get("TRANSLATION_MODEL_MR_EN", "Helsinki-NLP/opus-mt-mr-en"),
}


class TranslationUnavailableError(Exception):
    """Raised when a MarianMT model can't be loaded (no internet on first run, OOM, etc.)."""


def _get_pipeline(source_lang: str):
    if source_lang not in MODEL_NAMES:
        raise ValueError(f"No translation model configured for language '{source_lang}'")

    if source_lang in _MODEL_CACHE:
        return _MODEL_CACHE[source_lang]

    try:
        # Imported lazily too — torch/transformers are heavy imports we don't
        # want to pay for on every process start if translation is never used.
        from transformers import MarianMTModel, MarianTokenizer

        model_name = MODEL_NAMES[source_lang]
        logger.info("Loading MarianMT model '%s' (first use, one-time cost)...", model_name)
        tokenizer = MarianTokenizer.from_pretrained(model_name)
        model = MarianMTModel.from_pretrained(model_name)
        _MODEL_CACHE[source_lang] = (tokenizer, model)
        logger.info("MarianMT model '%s' loaded successfully.", model_name)
        return _MODEL_CACHE[source_lang]
    except Exception as exc:  # broad on purpose: network, disk, OOM, corrupt cache, etc.
        logger.error("Failed to load MarianMT model for '%s': %s", source_lang, exc)
        raise TranslationUnavailableError(
            f"Translation model for '{source_lang}' is unavailable: {exc}"
        ) from exc


def translate_to_english(text: str, source_lang: str) -> str:
    """
    Translate Hindi or Marathi text to English. Returns the input unchanged
    if source_lang is already 'en'.
    """
    if source_lang == "en":
        return text
    if not text or not text.strip():
        return text

    tokenizer, model = _get_pipeline(source_lang)

    batch = tokenizer([text], return_tensors="pt", padding=True, truncation=True)
    generated = model.generate(**batch, max_length=256, num_beams=4)
    translated = tokenizer.batch_decode(generated, skip_special_tokens=True)
    return translated[0].strip()


def is_model_cached(source_lang: str) -> bool:
    """Used by health/status endpoints to report whether a model is warm."""
    return source_lang in _MODEL_CACHE
