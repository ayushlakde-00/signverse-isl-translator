"""
Core linguistic analysis pipeline (spaCy). This is the stage feeding the
gloss generators (ai/gloss/): tokenize -> POS tag -> dependency parse ->
NER -> lemmatize, plus a lightweight sentence-simplification pass for long/
compound sentences (splitting on coordinating conjunctions so the gloss
engine processes clause-sized chunks instead of one long sentence).
"""
import logging
import spacy

logger = logging.getLogger("isl_translator")

_nlp_instance = None


def get_nlp(model_name: str = "en_core_web_sm"):
    global _nlp_instance
    if _nlp_instance is None:
        logger.info("Loading spaCy model '%s'...", model_name)
        _nlp_instance = spacy.load(model_name)
    return _nlp_instance


class Token:
    """Lightweight serializable wrapper around a spaCy token."""
    def __init__(self, spacy_token):
        self.text = spacy_token.text
        self.lemma = spacy_token.lemma_
        self.pos = spacy_token.pos_        # coarse POS: NOUN, VERB, AUX, DET...
        self.tag = spacy_token.tag_        # fine-grained tag
        self.dep = spacy_token.dep_        # dependency relation to head
        self.head_text = spacy_token.head.text
        self.is_stop = spacy_token.is_stop
        self.ent_type = spacy_token.ent_type_
        self.i = spacy_token.i

    def to_dict(self):
        return {
            "text": self.text, "lemma": self.lemma, "pos": self.pos,
            "tag": self.tag, "dep": self.dep, "head": self.head_text,
            "is_stop": self.is_stop, "ent_type": self.ent_type,
        }


class ParsedSentence:
    def __init__(self, spacy_span):
        self.text = spacy_span.text
        self.tokens = [Token(t) for t in spacy_span]
        self.entities = [
            {"text": ent.text, "label": ent.label_} for ent in spacy_span.ents
        ]
        self.is_question = spacy_span.text.strip().endswith("?")
        self.root = next((tok for tok in self.tokens if tok.dep == "ROOT"), None)


def simplify_and_split(text: str) -> list:
    """
    Splits compound sentences on top-level coordinating conjunctions
    ('and', 'but', 'so') so each resulting clause can be glossed
    independently — ISL typically signs one proposition at a time rather
    than mirroring English compound-sentence structure.
    """
    nlp = get_nlp()
    doc = nlp(text)
    clauses = []
    current_start = 0

    for token in doc:
        if token.dep_ == "cc" and token.head.dep_ == "ROOT":
            clause_text = doc[current_start:token.i].text.strip(" ,")
            if clause_text:
                clauses.append(clause_text)
            current_start = token.i + 1

    final_clause = doc[current_start:].text.strip(" ,")
    if final_clause:
        clauses.append(final_clause)

    return clauses if clauses else [text]


def parse_text(text: str) -> list:
    """
    Full pipeline entry point: returns a list of ParsedSentence objects,
    one per sentence (spaCy's own sentence boundary detection), each fully
    tokenized/tagged/parsed/lemmatized/NER-tagged.
    """
    nlp = get_nlp()
    doc = nlp(text)
    return [ParsedSentence(sent) for sent in doc.sents]
