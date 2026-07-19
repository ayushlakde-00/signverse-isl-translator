# Data Flow Diagrams

## DFD Level 0 — Context Diagram

```mermaid
flowchart LR
    User((User))
    Admin((Administrator))
    LLM[["Anthropic API<br/>(optional)"]]
    MT[["HuggingFace Hub<br/>(model download, first run)"]]

    System["ISL Translator<br/>System"]

    User -- "Text/voice input,<br/>feedback, settings" --> System
    System -- "Gloss, avatar animation,<br/>history, analytics" --> User
    Admin -- "User/dictionary management" --> System
    System -- "Audit log, global analytics" --> Admin
    System -- "English text (gloss prompt)" --> LLM
    LLM -- "Gloss tokens + confidence" --> System
    System -- "Model request (first use)" --> MT
    MT -- "MarianMT weights" --> System
```

## DFD Level 1 — Major Processes

```mermaid
flowchart TB
    User((User))

    P1["1.0<br/>Authenticate"]
    P2["2.0<br/>Process Translation"]
    P3["3.0<br/>Manage History &<br/>Favorites"]
    P4["4.0<br/>Collect Feedback"]
    P5["5.0<br/>Generate Analytics"]
    P6["6.0<br/>Administer System"]

    D1[("Users")]
    D2[("Translations")]
    D3[("Favorites")]
    D4[("Feedback")]
    D5[("Sign Dictionary /<br/>Animation Clips")]
    D6[("Audit Log")]

    User --> P1 --> D1
    User --> P2
    P2 --> D5
    P2 --> D2
    User --> P3
    P3 --> D2
    P3 --> D3
    User --> P4 --> D4
    D2 --> P4
    User --> P5
    D2 --> P5
    D4 --> P5
    User --> P6
    P6 --> D1
    P6 --> D5
    P6 --> D6
```

## DFD Level 2 — Process 2.0 "Process Translation" Decomposed

```mermaid
flowchart TB
    Input(["Input text"])

    P21["2.1 Detect Language"]
    P22["2.2 Translate to English<br/>(if hi/mr)"]
    P23["2.3 Correct Spelling & Grammar"]
    P24["2.4 Parse<br/>(tokenize/POS/dep/NER/lemmatize)"]
    P25["2.5 Generate Gloss<br/>(rule-based + optional LLM)"]
    P26["2.6 Match Sign Dictionary"]
    P27["2.7 Compute Confidence &<br/>Build Animation Sequence"]
    P28["2.8 Persist & Log"]

    D5[("Sign Dictionary /<br/>Animation Clips")]
    D2[("Translations")]
    D7[("Analytics Events")]

    Input --> P21 --> P22 --> P23 --> P24 --> P25 --> P26
    D5 --> P26
    P26 --> P27 --> P28
    P28 --> D2
    P28 --> D7
    P28 --> Output(["Gloss + confidence +<br/>animation_sequence"])
```
