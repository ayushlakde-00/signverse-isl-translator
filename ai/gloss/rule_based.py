"""
Rule-based English -> ISL gloss engine.

This is the deterministic, always-available gloss generator. It implements
documented ISL grammatical transformations rather than a literal word-order
mapping:

  1. Drop copula ("is/am/are/was/were" as a linking verb) — ISL does not
     require an equivalent of "to be" for simple predication.
  2. Drop articles (a/an/the) — ISL has no article system.
  3. WH-question words (WHERE/WHAT/WHO/WHEN/WHY/HOW) move to the END of the
     sentence — this is a well-documented ISL word-order rule, the reverse
     of English WH-fronting.
  4. Yes/no questions keep subject-object-verb order and rely on a
     non-manual marker (raised eyebrows) in real signing; gloss adds a
     trailing "Q" marker token since that facial-grammar cue can't be
     represented as a manual sign.
  5. General declarative clauses reorder from English SVO to ISL's
     dominant SOV (Subject-Object-Verb) order.
  6. Negation: "not/don't/doesn't/didn't/no" become a NOT token placed
     AFTER the verb (ISL negates post-verbally), and the auxiliary carrying
     the negation (do/does/did) is dropped.
  7. Time expressions (today, tomorrow, yesterday, at 5, in the morning...)
     move to the FRONT of the sentence — ISL is time-topic-comment ordered.
  8. Content words are lemmatized and upper-cased (gloss convention).
  9. Pronouns collapse to their gloss form (I/me/my -> I-ME).

This module is intentionally pure Python + spaCy only — no DB, no Flask —
so it's independently testable and reusable.
"""
from ai.nlp.linguistic_pipeline import simplify_and_split, parse_text

WH_WORDS = {"where", "what", "who", "when", "why", "how", "which"}
COPULA_LEMMAS = {"be"}
NEGATION_WORDS = {"not", "n't", "no", "never"}
TIME_WORDS = {
    "today", "tomorrow", "yesterday", "now", "later", "soon", "morning",
    "evening", "afternoon", "night", "week", "month", "year",
}
DROP_POS = {"DET"}  # articles etc.

PRONOUN_GLOSS_MAP = {
    "i": "I-ME", "me": "I-ME", "my": "I-ME", "mine": "I-ME",
    "you": "YOU", "your": "YOU", "yours": "YOU",
    "we": "WE-US", "us": "WE-US", "our": "WE-US",
    "he": "HE-SHE", "she": "HE-SHE", "him": "HE-SHE", "her": "HE-SHE",
    "they": "THEY", "them": "THEY", "their": "THEY",
}


class GlossResult:
    def __init__(self, tokens: list, source: str, base_confidence: float, notes: list = None):
        self.tokens = tokens
        self.source = source
        self.base_confidence = base_confidence
        self.notes = notes or []

    def to_dict(self):
        return {
            "gloss_tokens": self.tokens,
            "gloss_text": " ".join(self.tokens),
            "source": self.source,
            "base_confidence": round(self.base_confidence, 3),
            "notes": self.notes,
        }


def _gloss_word(token) -> str:
    lemma_lower = token.lemma.lower()
    if lemma_lower in PRONOUN_GLOSS_MAP:
        return PRONOUN_GLOSS_MAP[lemma_lower]
    # Use the lemma for verbs/nouns/adjectives so tense/plurality collapse to
    # the dictionary's base form (e.g. "wanted"/"wants" -> "WANT").
    return lemma_lower.upper()


def _generate_clause_gloss(sentence) -> tuple:
    """Returns (tokens, notes) for a single ParsedSentence."""
    tokens = sentence.tokens
    notes = []

    is_question = sentence.is_question
    wh_token = next((t for t in tokens if t.lemma.lower() in WH_WORDS), None)
    negated = any(t.text.lower() in NEGATION_WORDS or t.lemma.lower() == "not" for t in tokens)

    time_tokens, subject_tokens, object_tokens, verb_tokens, other_content = [], [], [], [], []

    for t in tokens:
        text_lower = t.text.lower()
        lemma_lower = t.lemma.lower()

        if t.pos == "PUNCT":
            continue
        if lemma_lower in COPULA_LEMMAS and t.dep == "ROOT":
            continue  # drop standalone copula ("is/are/was" as main verb)
        if t.pos in DROP_POS:
            continue  # drop articles
        if lemma_lower in WH_WORDS:
            continue  # handled separately (moved to end)
        if text_lower in NEGATION_WORDS or lemma_lower == "not":
            continue  # handled separately (NOT placed post-verb)
        if lemma_lower in ("do", "does", "did") and negated:
            continue  # drop the negation-carrying auxiliary itself

        gloss_word = _gloss_word(t)

        if lemma_lower in TIME_WORDS:
            time_tokens.append(gloss_word)
        elif t.dep in ("nsubj", "nsubjpass"):
            subject_tokens.append(gloss_word)
        elif t.dep in ("dobj", "pobj", "attr", "acomp"):
            object_tokens.append(gloss_word)
        elif t.pos in ("VERB", "AUX") and t.dep != "aux":
            verb_tokens.append(gloss_word)
        elif t.pos == "AUX" and t.dep == "aux":
            continue  # auxiliaries other than negation carriers are dropped (tense not glossed)
        else:
            other_content.append(gloss_word)

    # ISL dominant order: Time -> Topic/Subject -> Object -> Other -> Verb
    ordered = []
    ordered.extend(time_tokens)
    ordered.extend(subject_tokens)
    ordered.extend(object_tokens)
    ordered.extend(other_content)
    ordered.extend(verb_tokens)

    if negated:
        ordered.append("NOT")
        notes.append("Negation placed post-verbally per ISL negation rule.")

    if wh_token is not None:
        ordered.append(_gloss_word(wh_token))
        notes.append("WH-word moved to sentence-final position per ISL question grammar.")
    elif is_question:
        ordered.append("Q")
        notes.append("Yes/no question marker appended (represents non-manual raised-eyebrow marker).")

    # Deduplicate consecutive repeats (e.g. pronoun appearing as both subject and possessive).
    deduped = []
    for tok in ordered:
        if not deduped or deduped[-1] != tok:
            deduped.append(tok)

    return deduped, notes


def generate_rule_based_gloss(english_text: str) -> GlossResult:
    """
    Main entry point. Splits compound sentences into clauses, glosses each
    independently, and concatenates. Confidence is deterministic and scales
    down slightly for longer/more complex input (more clauses = more
    opportunity for a rule mismatch).
    """
    if not english_text or not english_text.strip():
        return GlossResult([], "rule_based", 0.0, ["Empty input."])

    all_tokens = []
    all_notes = []
    clause_texts = simplify_and_split(english_text)

    for clause in clause_texts:
        parsed_sentences = parse_text(clause)
        for sentence in parsed_sentences:
            clause_tokens, clause_notes = _generate_clause_gloss(sentence)
            all_tokens.extend(clause_tokens)
            all_notes.extend(clause_notes)

    # Base confidence: high and deterministic since these are fixed grammar
    # rules, tapering slightly for longer outputs where more rules fired.
    base_confidence = max(0.6, 0.9 - 0.02 * max(0, len(all_tokens) - 5))

    return GlossResult(all_tokens, "rule_based", base_confidence, all_notes)
