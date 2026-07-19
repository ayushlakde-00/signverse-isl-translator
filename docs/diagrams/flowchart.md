# Flowchart — Translation Pipeline

```mermaid
flowchart TD
    A([User submits text]) --> B[Detect Language]
    B --> C{Language?}
    C -->|Hindi or Marathi| D[MarianMT Translation to English]
    C -->|English| E
    D --> E[Spell Correction]
    E --> F[Grammar Correction]
    F --> G[spaCy: Tokenize, POS Tag,<br/>Dependency Parse, NER, Lemmatize]
    G --> H[Sentence Simplification<br/>split compound clauses]
    H --> I[Rule-Based Gloss Generation]
    I --> J{ANTHROPIC_API_KEY<br/>configured?}
    J -->|No| N[Use Rule-Based Gloss]
    J -->|Yes| K[LLM-Assisted Gloss Generation]
    K --> L{Rule-based and LLM<br/>agree? overlap >= 0.6}
    L -->|Yes| M[Hybrid: rule-based tokens,<br/>confidence boosted]
    L -->|No| O{LLM confidence >=<br/>threshold?}
    O -->|Yes| P[Use LLM-Assisted Gloss]
    O -->|No| N
    N --> Q[Sign Dictionary Matching]
    M --> Q
    P --> Q
    Q --> R{Token matched?}
    R -->|Yes| S[Add animation clip<br/>to sequence]
    R -->|No| T[Fingerspell letter-by-letter]
    S --> U[Compute Final Confidence Score]
    T --> U
    U --> V[Persist Translation +<br/>Log Analytics Event]
    V --> W([Return result: gloss, confidence,<br/>animation_sequence])
```

Corresponds to `backend/app/services/translation_pipeline.py::run_translation_pipeline()`.
