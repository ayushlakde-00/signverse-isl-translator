# Sequence Diagram — Translation Request

```mermaid
sequenceDiagram
    actor U as User
    participant FE as React Frontend
    participant API as Flask API (translation blueprint)
    participant PL as Translation Pipeline
    participant AI as ai/ (NLP + Gloss)
    participant DS as Dictionary Service
    participant DB as Database
    participant AV as 3D Avatar (R3F)

    U->>FE: Types/speaks text, clicks "Translate"
    FE->>API: POST /api/translations {input_text} (JWT Bearer)
    API->>API: Validate JWT, validate input schema
    API->>PL: run_translation_pipeline(text)
    PL->>AI: detect_language(text)
    AI-->>PL: language
    alt Hindi or Marathi
        PL->>AI: translate_to_english(text, lang)
        AI-->>PL: english_text
    end
    PL->>AI: normalize_text (spell + grammar)
    AI-->>PL: normalized_text
    PL->>AI: generate_gloss(normalized_text)
    AI-->>PL: HybridGlossResult (tokens, source, confidence)
    PL->>DS: match_gloss_to_animations(tokens)
    DS->>DB: query SignDictionaryEntry, AnimationClip
    DB-->>DS: dictionary rows
    DS-->>PL: DictionaryMatchResult (animation_sequence, unknown_words)
    PL-->>API: PipelineResult
    API->>DB: INSERT Translation row
    API->>DB: INSERT AnalyticsEvent row
    DB-->>API: translation.id
    API-->>FE: 201 {gloss_text, confidence_score, animation_sequence, ...}
    FE->>AV: playSequence(animation_sequence)
    AV->>AV: SequencePlayer steps through clips, blends poses each frame
    AV-->>U: Avatar signs the translation
```
