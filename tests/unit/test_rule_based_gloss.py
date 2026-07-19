from ai.gloss.rule_based import generate_rule_based_gloss


class TestRuleBasedGloss:
    def test_wh_question_moves_wh_word_to_end(self):
        result = generate_rule_based_gloss("Where is the hospital?")
        assert result.tokens[-1] == "WHERE"
        assert "HOSPITAL" in result.tokens

    def test_articles_are_dropped(self):
        result = generate_rule_based_gloss("Where is the hospital?")
        assert "THE" not in result.tokens

    def test_copula_is_dropped(self):
        result = generate_rule_based_gloss("The doctor is here today")
        assert "BE" not in result.tokens

    def test_negation_placed_post_verbally(self):
        result = generate_rule_based_gloss("I do not want food")
        assert result.tokens[-1] == "NOT"
        want_index = result.tokens.index("WANT")
        not_index = result.tokens.index("NOT")
        assert not_index > want_index

    def test_time_expression_fronted(self):
        result = generate_rule_based_gloss("The doctor is here today")
        assert result.tokens[0] == "TODAY"

    def test_yes_no_question_gets_q_marker(self):
        result = generate_rule_based_gloss("Are you a student?")
        assert result.tokens[-1] == "Q"

    def test_pronoun_collapsing(self):
        result = generate_rule_based_gloss("I want water")
        assert "I-ME" in result.tokens

    def test_compound_sentence_split_and_glossed(self):
        result = generate_rule_based_gloss("I need help and I want water")
        assert "HELP" in result.tokens
        assert "WATER" in result.tokens

    def test_empty_input_returns_empty_gloss(self):
        result = generate_rule_based_gloss("")
        assert result.tokens == []
        assert result.base_confidence == 0.0

    def test_confidence_is_within_valid_range(self):
        result = generate_rule_based_gloss("Where is the hospital?")
        assert 0.0 <= result.base_confidence <= 1.0
