"""
Sign dictionary matching + animation sequence builder.

Bridges the pure-Python ai/ gloss output to the database (Module 2's
SignDictionaryEntry / AnimationClip tables). This is the pipeline's
"Sign Dictionary Matching" and "Animation Sequence Generation" stages.

For any gloss token with no dictionary entry, falls back to fingerspelling:
splits the token into letters and looks up each letter in the
`category='alphabet'` dictionary rows, so an unrecognized word is still
signed (letter-by-letter) rather than silently dropped.
"""
import logging
from backend.app.extensions import db
from backend.app.models import SignDictionaryEntry, AnimationClip, SignCategory

logger = logging.getLogger("isl_translator")

DEFAULT_BLEND_MS = 150


class DictionaryMatchResult:
    def __init__(self, matched_tokens, unknown_tokens, animation_sequence):
        self.matched_tokens = matched_tokens
        self.unknown_tokens = unknown_tokens
        self.animation_sequence = animation_sequence

    @property
    def match_ratio(self) -> float:
        total = len(self.matched_tokens) + len(self.unknown_tokens)
        if total == 0:
            return 1.0
        return len(self.matched_tokens) / total

    def to_dict(self):
        return {
            "matched_tokens": self.matched_tokens,
            "unknown_tokens": self.unknown_tokens,
            "animation_sequence": self.animation_sequence,
            "match_ratio": round(self.match_ratio, 3),
        }


def _fingerspell_token(gloss_token: str) -> list:
    """
    Returns a list of animation-sequence entries for fingerspelling a token
    letter by letter. Non-alphabetic characters (hyphens in tokens like
    'I-ME', digits) are skipped since they have no individual fingerspelled sign.
    """
    entries = []
    letters = [ch for ch in gloss_token.upper() if ch.isalpha()]
    if not letters:
        return entries

    # Batch-fetch all alphabet entries once instead of one query per letter.
    alphabet_entries = {
        entry.gloss_token: entry
        for entry in db.session.query(SignDictionaryEntry)
        .filter(SignDictionaryEntry.category == SignCategory.ALPHABET)
        .all()
    }

    for letter in letters:
        entry = alphabet_entries.get(letter)
        if entry is None:
            logger.warning("No fingerspelling clip found for letter '%s' — skipping.", letter)
            continue
        clip = entry.animation_clip
        entries.append({
            "clip_id": clip.id,
            "clip_name": clip.name,
            "gloss_token": f"FS:{letter}",
            "duration_ms": clip.duration_ms,
            "blend_ms": DEFAULT_BLEND_MS,
        })
    return entries


def match_gloss_to_animations(gloss_tokens: list) -> DictionaryMatchResult:
    """
    Main entry point. For each gloss token: try an exact dictionary match,
    then a synonym match, then fall back to fingerspelling. Builds the
    ordered animation_sequence consumed directly by the frontend avatar
    (Module 6).
    """
    if not gloss_tokens:
        return DictionaryMatchResult([], [], [])

    # Batch-fetch every dictionary entry once (small table, cheaper than N queries).
    all_entries = db.session.query(SignDictionaryEntry).all()
    exact_index = {entry.gloss_token: entry for entry in all_entries}
    synonym_index = {}
    for entry in all_entries:
        for synonym in (entry.synonyms or []):
            synonym_index.setdefault(synonym.upper(), entry)

    matched_tokens, unknown_tokens, animation_sequence = [], [], []

    for token in gloss_tokens:
        token_upper = token.upper()
        entry = exact_index.get(token_upper) or synonym_index.get(token_upper)

        if entry is not None:
            clip = entry.animation_clip
            animation_sequence.append({
                "clip_id": clip.id,
                "clip_name": clip.name,
                "gloss_token": entry.gloss_token,
                "duration_ms": clip.duration_ms,
                "blend_ms": DEFAULT_BLEND_MS,
            })
            matched_tokens.append(token_upper)
        else:
            fingerspell_entries = _fingerspell_token(token_upper)
            if fingerspell_entries:
                animation_sequence.extend(fingerspell_entries)
            unknown_tokens.append(token_upper)

    return DictionaryMatchResult(matched_tokens, unknown_tokens, animation_sequence)
