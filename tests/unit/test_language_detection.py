from ai.nlp.language_detection import detect_language


class TestLanguageDetection:
    def test_english_detected_via_script(self):
        result = detect_language("Where is the hospital?")
        assert result.language == "en"
        assert result.method == "script_based"

    def test_avoids_norwegian_misdetection(self):
        # Classic langdetect trap: short English words like "no" often get
        # misclassified as Norwegian by pure statistical detectors.
        result = detect_language("no")
        assert result.language == "en"

    def test_hindi_detected_via_marker_words(self):
        result = detect_language("मुझे पानी चाहिए")
        assert result.language == "hi"

    def test_marathi_detected_via_marker_words(self):
        result = detect_language("मला पाणी हवे आहे")
        assert result.language == "mr"

    def test_empty_input_defaults_safely(self):
        result = detect_language("")
        assert result.language == "en"
        assert result.confidence == 0.0
