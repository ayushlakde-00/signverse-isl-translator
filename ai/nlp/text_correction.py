"""
Text correction: spell correction (SymSpell, offline, bundled frequency
dictionary) and grammar correction (LanguageTool via language_tool_python,
which downloads a ~200MB Java tool on first use).

Both are wrapped so that if the underlying resource genuinely can't load
(no internet on first LanguageTool run, no Java installed, etc.) the
pipeline degrades to a no-op pass-through rather than crashing the whole
translation request — spell/grammar correction is a quality improvement,
not something a translation should hard-fail without.
"""
import logging
import re

logger = logging.getLogger("isl_translator")

_symspell_instance = None
_symspell_load_failed = False

_language_tool_instance = None
_language_tool_load_failed = False


def _get_symspell():
    global _symspell_instance, _symspell_load_failed
    if _symspell_instance is not None or _symspell_load_failed:
        return _symspell_instance
    try:
        import pkg_resources
        from symspellpy import SymSpell, Verbosity

        sym_spell = SymSpell(max_dictionary_edit_distance=2, prefix_length=7)
        dictionary_path = pkg_resources.resource_filename(
            "symspellpy", "frequency_dictionary_en_82_765.txt"
        )
        sym_spell.load_dictionary(dictionary_path, term_index=0, count_index=1)
        _symspell_instance = sym_spell
        logger.info("SymSpell dictionary loaded.")
    except Exception as exc:
        logger.warning("SymSpell unavailable, spell correction disabled: %s", exc)
        _symspell_load_failed = True
        _symspell_instance = None
    return _symspell_instance


def correct_spelling(text: str) -> str:
    """
    Word-level spell correction. Preserves punctuation and casing of the
    original where possible; only swaps in a correction when SymSpell finds
    one within edit distance 2 for an out-of-vocabulary word.
    """
    sym_spell = _get_symspell()
    if sym_spell is None:
        return text

    from symspellpy import Verbosity

    def correct_word(match):
        word = match.group(0)
        if len(word) <= 2 or word.isupper():
            # Skip very short words and ALL-CAPS tokens (likely acronyms/gloss-like input).
            return word
        suggestions = sym_spell.lookup(word.lower(), Verbosity.CLOSEST, max_edit_distance=2)
        if not suggestions or suggestions[0].term == word.lower():
            return word
        corrected = suggestions[0].term
        if word[0].isupper():
            corrected = corrected.capitalize()
        return corrected

    return re.sub(r"[A-Za-z]+", correct_word, text)


def _get_language_tool():
    global _language_tool_instance, _language_tool_load_failed
    if _language_tool_instance is not None or _language_tool_load_failed:
        return _language_tool_instance
    try:
        import language_tool_python
        _language_tool_instance = language_tool_python.LanguageTool("en-US")
        logger.info("LanguageTool grammar checker loaded.")
    except Exception as exc:
        logger.warning("LanguageTool unavailable, grammar correction disabled: %s", exc)
        _language_tool_load_failed = True
        _language_tool_instance = None
    return _language_tool_instance


def correct_grammar(text: str) -> str:
    """Applies LanguageTool's suggested corrections. No-op if the tool isn't available."""
    tool = _get_language_tool()
    if tool is None:
        return text
    try:
        return tool.correct(text)
    except Exception as exc:
        logger.warning("Grammar correction failed at runtime, returning original text: %s", exc)
        return text


def normalize_text(text: str, apply_spellcheck: bool = True, apply_grammar: bool = True) -> str:
    """Convenience wrapper chaining spell then grammar correction."""
    result = text
    if apply_spellcheck:
        result = correct_spelling(result)
    if apply_grammar:
        result = correct_grammar(result)
    return result
