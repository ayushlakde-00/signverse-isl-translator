# Research Paper Content

**AI-Based Text to Sign Language Translation System Using NLP and 3D Avatar**

*This document assembles the academic-report sections (Abstract through IEEE
References) referencing the actual system built in Modules 1-11. Literature
survey citations below are real, verifiable publications found via search
during Module 12 — not fabricated references. Verify page numbers/exact
venue details against the source before final submission, as bibliographic
metadata from aggregators can vary slightly from the publisher's own record.*

---

## Abstract

Communication between India's Deaf and hard-of-hearing community — over 18
million people — and non-signing individuals remains constrained by a
shortage of interpreters and standardized Indian Sign Language (ISL)
technology, most existing sign-language translation research having
targeted American Sign Language (ASL) or other resource-richer sign
languages. This work presents a full-stack AI-based system that translates
English, Hindi, and Marathi text into ISL, rendered through a real-time
animated 3D avatar. The system implements a complete NLP pipeline —
language detection, machine translation, spell/grammar correction,
dependency parsing, and named entity recognition — feeding a hybrid gloss
generation engine that combines deterministic ISL grammar rules (SOV
reordering, WH-word finalization, post-verbal negation, time-fronting)
with an optional large-language-model-assisted path, arbitrated by a
confidence scorer that automatically falls back to the rule-based engine
when AI-assisted confidence is low. Generated gloss tokens are matched
against a sign dictionary and rendered by a custom, data-driven humanoid
rig built from primitive geometry rather than a licensed 3D model,
guaranteeing the system has no external asset dependency. The system
additionally provides user accounts, translation history, a feedback
loop, personal and administrative analytics, speech-to-text and
text-to-speech, offline translation caching, and role-based
administration. The full stack was validated with 110 automated tests
(78 backend, 32 frontend) achieving 87% backend code coverage, and
hardened with brute-force login protection, security response headers,
and audit logging of administrative actions.

**Keywords:** Indian Sign Language, Natural Language Processing, Machine
Translation, Sign Language Gloss Generation, 3D Avatar Animation,
Accessibility, Human-Computer Interaction

---

## 1. Introduction

Sign languages are complete, grammatically independent languages — ISL is
not a signed form of English or Hindi, but has its own word order,
negation rules, and question structure. A translation system that maps
English words to ISL signs one-for-one in English order therefore fails
to produce comprehensible ISL; it produces English wearing ISL's
vocabulary. This project's central technical premise is that a usable ISL
translator must perform an actual grammatical transformation — reordering
Subject-Verb-Object into ISL's dominant Subject-Object-Verb pattern,
relocating WH-question words to the end of the sentence, and placing
negation after the verb — rather than a literal word-for-word gloss
substitution [2], [7].

The system further targets a specific, often-overlooked gap: most
published sign-language-translation research addresses ASL or targets
sign *recognition* (video/gesture → text) rather than sign *production*
(text → animated signing) [5], [9]. ISL-specific production systems, and
particularly ones covering the Hindi/Marathi-to-ISL path relevant to a
large share of India's population, are comparatively underexplored [1],
[4], [6].

## 2. Problem Statement

India's Deaf community faces a persistent shortage of qualified ISL
interpreters relative to population size, restricting access to
healthcare, education, government services, and everyday communication.
Existing assistive tools are fragmented: some handle only English input,
most rely on prerecorded video clips (rigid, storage-heavy, and unable to
render novel sentences), and few implement genuine ISL grammatical
restructuring rather than a literal gloss mapping [3], [6]. There is a
need for a system that (a) accepts multilingual input reflecting India's
linguistic diversity, (b) performs real ISL grammar transformation, (c)
renders output through a scalable, real-time animation method rather than
a finite video library, and (d) remains usable without dependency on paid
external AI services.

## 3. Objectives

1. Accept text input in English, Hindi, and Marathi, with automatic language detection.
2. Translate Hindi/Marathi input into English as an intermediate representation.
3. Apply a full NLP pipeline (tokenization, POS tagging, dependency parsing, NER, lemmatization) to the English text.
4. Generate ISL gloss via genuine grammatical transformation, not word substitution.
5. Combine a deterministic rule-based gloss engine with an optional LLM-assisted engine, with automatic confidence-based fallback.
6. Render the resulting gloss as real-time 3D avatar animation with no external model/asset dependency.
7. Provide the surrounding application layer expected of a production system: accounts, history, feedback, analytics, accessibility options, and administration.
8. Validate the system with an automated test suite covering unit, integration, API, and security concerns.

## 4. Existing System

Prior ISL-focused systems in the literature fall into three broad
categories:

- **Recognition-focused systems** (sign → text), using CNN/LSTM/Transformer
  models on video or sensor input (e.g., leap-motion, MediaPipe-based
  pipelines) [9], [11]. These solve the opposite direction of the problem
  this project addresses.
- **Rule-based or hybrid gloss-generation systems**, such as the ISL
  grammar-based sign language generation system of Bhatia et al. [7] and
  the hybrid machine-translation gloss-generation approach proposed by
  Mishra et al. [referenced within 5], which establish that rule-based ISL
  grammar transformation is a viable and previously-validated technique —
  this project's rule-based engine follows the same category of approach.
- **Avatar-rendering systems**, which range from notation-driven avatars
  scripted in HamNoSys/SiGML (e.g., JASigning) to modern SMPL-X-mesh or
  diffusion-model-driven signing avatars [14], [15]. A recurring limitation
  noted across this literature is the "uncanny valley" effect of rigid or
  unnatural avatar motion, and a general reliance on large annotated
  motion-capture datasets that are not available for ISL at the scale
  needed for data-driven synthesis [14].

Speech-input variants also exist — an audio-to-ISL system combining speech
recognition, NLP-based syntactic restructuring, and a CNN gesture-mapping
model has been proposed [1], and a two-way LSTM-based translator
supporting paragraph-level text-to-sign translation has been reported with
88% real-time recognition accuracy on its reverse (sign-to-text) direction
[11]. Neither integrates the specific combination this project targets:
multilingual (Hindi/Marathi/English) text input, a confidence-arbitrated
hybrid rule-based/LLM gloss engine, and a dependency-free procedurally
generated avatar.

## 5. Proposed System

This project proposes an end-to-end pipeline (detailed fully in
`docs/SDD.md` §5 and `docs/diagrams/flowchart.md`) that: detects input
language; machine-translates Hindi/Marathi to English via MarianMT;
applies spell and grammar correction; parses the corrected text with
spaCy; generates ISL gloss via a rule-based engine implementing the SOV
reordering, WH-finalization, post-verbal negation, and time-fronting
transformations described in Section 6; optionally cross-checks this
against an LLM-generated gloss, using token-overlap agreement to boost
confidence or, on disagreement, using the LLM's self-reported confidence
against a threshold to decide whether to trust the AI-assisted gloss or
automatically fall back to the rule-based one; matches the final gloss
tokens against a sign dictionary (with fingerspelling fallback for
unmatched words); and renders the result via a real-time, primitive-geometry
humanoid rig animated by a custom keyframe-blending engine — avoiding
the licensed/downloaded-model dependency and dataset-scale requirements
noted as limitations in the avatar literature above [14], [21].

## 6. Literature Survey

**ISL recognition and translation, broadly.** Damdoo et al. [2] provide an
integrative survey of ISL recognition and translation work, summarizing
machine-learning, deep-learning, and gesture-based recognition techniques
and cataloguing available ISL datasets; the same body of work also
introduces iSign, a benchmark spanning multiple ISL NLP tasks including
text-to-pose generation [2]. A complementary survey specifically covering
AI approaches to ISL translation situates rule-based, statistical, and
neural gloss-generation methods against each other and against
pose-estimation techniques such as part-affinity-field-based 2D/3D pose
estimation [5].

**Gloss generation.** Bhatia et al. [7] present a sign-language generation
system explicitly grounded in ISL grammar rules — directly supporting this
project's premise that rule-based grammatical transformation, rather than
literal translation, is necessary for comprehensible ISL output. A hybrid
machine-translation approach to gloss generation from English text has
also been proposed [cited within 5], combining rule-based and
statistical/learned components — the same hybrid philosophy this project's
`ai/gloss/engine.py` implements, differing in that this project's hybrid
arbitration uses a general-purpose LLM (optionally) rather than a
purpose-trained statistical model, chosen for accessibility (no training
corpus required) at some cost to domain specialization.

**Sign-language machine translation, generally.** Núñez-Marcos et al. [6]
survey sign-language machine translation broadly, situating text-to-gloss
and gloss-to-pose as a common two- (or three-) stage pipeline — the same
decomposition (Text-to-Gloss, then gloss-to-animation) this project
follows, consistent with a broader pattern identified across sign-language
production research [13].

**3D avatar synthesis.** Signing avatars have been built via notation-based
scripting (e.g., HamNoSys/SiGML-driven systems such as JASigning), motion
capture (e.g., the Paula avatar), and, more recently, data-driven and
generative approaches including SMPL-X mesh regression and diffusion
models trained on motion-capture corpora [14], [15]. Kipp et al.'s work on
avatar comprehensibility highlights that avatar-based systems, whatever
their generation method, consistently under-perform human signers on
comprehensibility, and that non-manual features (facial expression,
prosody) remain an open challenge even in state-of-the-art systems [20] —
directly informing this project's scoping decision to prioritize a
functionally complete manual-sign pipeline over an initially unattainable
full non-manual-feature avatar. Open-source, dependency-light avatar
players such as MMS-Player [21] demonstrate that parametric, data-driven
avatar animation (as opposed to large learned motion models) remains a
practical, currently-used approach for sign synthesis — the approach this
project also takes, for the same reasons of accessibility and
reproducibility without a large training corpus.

**Speech-to-ISL variants.** Multiple applied systems combine speech
recognition with NLP-driven ISL conversion, using CNN- or
Transformer-based gesture mapping downstream of the NLP stage [1], [3],
[10]; a two-way (bidirectional) LSTM-based ISL translator has also been
reported, achieving 88% recognition accuracy on real-time sign-to-text
translation using MediaPipe-derived features, with its forward
(text-to-sign) direction supporting paragraph-level input via NLP [11].
This project's Module 8 speech-to-text feature (browser-native Web Speech
API) covers the same input modality without requiring a dedicated speech
model, at the cost of browser-dependent availability.

## 7. Methodology

The system was implemented in 13 dependency-ordered modules — a
scaffolding-first, database-second, backend-third build order chosen so
each layer could be independently unit-tested before the next layer
depended on it (full build log: `docs/PROGRESS.md`). The core
gloss-generation methodology (detailed algorithmically in `docs/SDD.md`
§5) is:

1. **Language identification** via a hybrid script-detection +
   statistical-classifier approach, since pure statistical detection
   (langdetect) is unreliable on short text and prone to
   false-positive misclassification.
2. **Normalization** — MarianMT neural machine translation for
   Hindi/Marathi→English, followed by SymSpell-based spell correction and
   LanguageTool-based grammar correction.
3. **Linguistic analysis** — spaCy-based tokenization, POS tagging,
   dependency parsing, named-entity recognition, and lemmatization,
   additionally splitting compound sentences on coordinating conjunctions
   so each clause is glossed independently.
4. **Gloss generation** — a rule-based engine applying five ISL-specific
   transformations (described in Section 6), run unconditionally; an
   optional LLM-assisted engine, run only when configured; and a
   confidence scorer that computes token-overlap agreement between the two
   and either boosts confidence (on agreement), defers to the LLM (on
   disagreement with high self-reported LLM confidence), or automatically
   falls back to the rule-based result (on disagreement with low LLM
   confidence) — directly implementing the "automatic fallback on low
   confidence" requirement central to this project's design.
5. **Dictionary matching and rendering** — gloss tokens matched against a
   sign dictionary (exact and synonym matching), with unmatched tokens
   rendered via letter-by-letter fingerspelling rather than silently
   dropped, and the resulting animation sequence played back via a custom
   keyframe-interpolation and cross-fade-blending engine driving a
   36-bone procedurally-generated rig.

**Validation methodology**: each module was verified by execution (not
static review alone) during development — e.g., the rule-based gloss
engine's output was checked against expected ISL word order across
question, negation, time-expression, and compound-sentence test cases;
the hybrid confidence-arbitration logic was verified across all four of
its decision branches by mocking the LLM response; and the full system was
covered by 110 automated tests spanning unit, integration, API, and
security layers (`docs/TESTING_REPORT.md`).

## 8. Algorithms

### 8.1 Rule-Based ISL Gloss Generation

```
Input: English sentence (post spell/grammar correction)
Output: Ordered list of gloss tokens

1. Parse sentence with dependency parser; split into clauses on
   coordinating conjunctions.
2. For each clause:
   a. Classify each token: TIME / SUBJECT / OBJECT / VERB / OTHER,
      discarding articles, copula ("be" as main verb), and
      non-negation auxiliaries.
   b. Detect negation (not/never/n't) and the WH-word (if any),
      removing them from the main token stream.
   c. Lemmatize and uppercase remaining content tokens; collapse
      pronouns to canonical gloss forms (I/me/my -> I-ME, etc.)
   d. Reassemble in order: TIME, SUBJECT, OBJECT, OTHER, VERB.
   e. If negated: append NOT.
   f. If a WH-word was present: append it (WH-finalization).
      Else if the clause was a yes/no question: append Q.
3. Concatenate all clauses' token lists.
4. Compute base confidence, tapering slightly for longer output.
```

### 8.2 Hybrid Confidence Arbitration

```
Input: rule_result, llm_result (nullable), threshold
Output: final gloss tokens, source label, confidence

1. If llm_result is null (no API key or call failed):
     return rule_result, source=RULE_BASED
2. overlap = |tokens_rule ∩ tokens_llm| / |tokens_rule ∪ tokens_llm|
3. If overlap >= 0.6:
     return rule_result.tokens, source=HYBRID,
            confidence = min(0.99, rule_conf + 0.15 * overlap)
4. Else if llm_result.confidence >= threshold:
     return llm_result.tokens, source=LLM_ASSISTED,
            confidence = llm_result.confidence
5. Else:
     return rule_result.tokens, source=RULE_BASED,
            confidence = rule_result.confidence   # automatic fallback
```

### 8.3 Sign Dictionary Matching with Fingerspelling Fallback

```
Input: gloss tokens, sign dictionary (exact + synonym index)
Output: matched animation sequence, unknown token list

For each gloss token:
    If exact match in dictionary: append its animation clip.
    Else if a synonym match exists: append that entry's clip.
    Else: split token into letters, look up each letter's
          fingerspelling clip, append all found; record token
          as unknown.
```

## 9. Advantages

- Genuine ISL grammatical transformation rather than literal word mapping,
  directly informed by rule-based gloss-generation literature [7].
- Functions fully without any paid external AI service — the LLM-assisted
  path is strictly additive, addressing a practical deployability gap not
  always addressed in learned/neural-only sign-production systems that
  require large training corpora or continuous API access [6], [15].
- Zero external 3D-asset dependency (procedurally generated rig), avoiding
  both licensing constraints and the internet-dependency of downloading a
  character model at deploy time.
- Automatic confidence-based fallback directly mitigates the risk of a
  silently wrong AI-generated gloss reaching the user.
- Multilingual input (English/Hindi/Marathi) addresses a documented gap —
  most published ISL systems and broader sign-language MT surveys focus
  overwhelmingly on English-source input [6].
- Validated by a real automated test suite (110 tests) rather than manual
  spot-checking alone.

## 10. Limitations

- The avatar's visual fidelity (primitive-geometry rig) is lower than
  mesh/motion-capture-based avatars in the literature [14], [15], [20], a
  deliberate tradeoff for zero external dependency, consistent with this
  project's scope as a final-year academic build rather than a
  production-grade signing-avatar product.
- Non-manual features (facial expression, mouth morphemes, eyebrow
  raises beyond a single "Q" gloss marker) are not modeled — a limitation
  shared with most avatar-based SLP systems in the literature, and
  explicitly identified as an open research problem for comprehensibility [20].
- The sign dictionary (~23 seeded entries) covers only a demonstration
  subset of ISL vocabulary; broader coverage requires a larger annotated
  lexicon, which is a known scarce resource for ISL specifically [2], [9].
- MarianMT and LanguageTool both require a one-time internet-dependent
  model download on first use, a partial exception to the "fully offline"
  goal (documented transparently in `docs/PROGRESS.md`).
- The rule-based gloss engine, like other rule-based approaches in the
  literature [7], cannot capture every ISL construction (e.g., classifier
  predicates, spatial referencing) — it targets the common sentence
  patterns in the supported categories (greetings, healthcare, emergency,
  etc.) rather than unconstrained ISL generation.

## 11. Future Scope

- Expand the sign dictionary via bulk import from a larger ISL lexicon resource.
- Add non-manual feature animation (facial expression, mouth
  morphemes) to the avatar rig, informed by the comprehensibility research
  identifying this as the primary remaining gap versus human signers [20].
- Optionally support a higher-fidelity avatar (SMPL-X or similar
  mesh-based model) as a configurable alternative to the current
  primitive rig, for deployments where the external-dependency tradeoff
  is acceptable.
- Explore fine-tuning a smaller, ISL-specific gloss-generation model as an
  offline alternative to the general-purpose LLM-assisted path, following
  the hybrid rule-based/statistical precedent in the literature [5].
- Add sign-to-text (recognition) as a reverse pipeline, enabling
  bidirectional communication, drawing on the substantial existing ISL
  recognition literature [2], [9], [11].
- Extend multilingual input beyond English/Hindi/Marathi to other
  scheduled Indian languages.

## 12. Conclusion

This project demonstrates that a genuinely grammatical, multilingual
text-to-ISL translation system can be built without dependency on
proprietary 3D avatar assets or mandatory paid AI services, while still
supporting an optional AI-assisted quality path with a principled,
automatic confidence-based fallback. Grounded in and consistent with the
existing ISL translation and sign-language-production literature — which
consistently identifies rule-based grammatical transformation, hybrid
rule-based/learned gloss generation, and avatar-based (rather than
video-based) rendering as viable, actively-researched approaches — the
system implements a complete pipeline from raw multilingual text through
to real-time 3D signed animation, validated by 110 automated tests across
unit, integration, API, and security layers. The identified limitations
(avatar fidelity, non-manual features, dictionary coverage) mirror gaps
acknowledged across the broader sign-language-production research
community, positioning this system's future work within an established
research trajectory rather than an isolated one.

## 13. IEEE References

[1] "A Real-Time Audio-to-Indian Sign Language Translation System Using
NLP and Deep Learning," ResearchGate, 2025. [Online]. Available:
https://www.researchgate.net/publication/392159580

[2] R. Damdoo et al., "An integrative survey on Indian sign language
recognition and translation," *IET Image Processing*, 2025, doi:
10.1049/ipr2.70000.

[3] "Indian Sign Language (ISL) Translator: AI-Powered Bidirectional
Translation System," *International Journal for Research in Applied
Science & Engineering Technology (IJRASET)*. [Online]. Available:
https://www.ijraset.com/research-paper/indian-sign-language-isl-translator-ai-powered-bidirectional-translation-system

[4] N. P. Desai and V. K. Dabhi, "Taxonomic survey of resources for Hindi
Language NLP systems," arXiv:2102.00214, 2021.

[5] "A Survey on Indian Sign Language Translation Using Artificial
Intelligence," in *Lecture Notes in Networks and Systems*, vol. 730,
Springer, 2023, doi: 10.1007/978-981-99-3963-3_33.

[6] A. Núñez-Marcos, O. Perez-de-Viñaspre, and G. Labaka, "A survey on
sign language machine translation," *Expert Systems with Applications*,
vol. 213, p. 118993, 2023, doi: 10.1016/j.eswa.2022.118993.

[7] P. Bhatia, S. Verma, and S. Kaur, "Sign language generation system
based on Indian sign language grammar," *ACM Transactions on Asian and
Low-Resource Language Information Processing*, vol. 19, no. 4, pp. 1–26,
2020, doi: 10.1145/3384202.

[8] "Speech to Indian Sign Language Translator," ResearchGate, 2021.
[Online]. Available: https://www.researchgate.net/publication/354878722

[9] M. Safeel, T. Sukumar, K. S. Shashank, M. D. Arman, R. Shashidhar,
and S. B. Puneeth, "Sign language recognition techniques - A review,"
cited in Damdoo et al. [2].

[10] G. Bharati et al., "Speech-to-Indian-Sign-Language NLP pipeline,"
cited in "Speech to Indian Sign Language Translator" [8].

[11] "Two Way Indian Sign Language Translator using LSTM and NLP,"
*International Journal for Research in Applied Science & Engineering
Technology (IJRASET)*. [Online]. Available:
https://www.ijraset.com/research-paper/two-way-indian-sign-language-translator-using-lstm-and-nlp

[12] "BhashaSutra: A Task-Centric Unified Survey of Indian NLP Datasets,
Corpora, and Resources," arXiv:2604.18423.

[13] "Speak2Sign3D: A Multi-modal Pipeline for English Speech to American
Sign Language Translation," arXiv:2507.06530, 2025.

[14] F. Baltatzis et al., "Neural Sign Actors: A diffusion model for 3D
sign language production from text," in *Proc. IEEE/CVF Conference on
Computer Vision and Pattern Recognition (CVPR)*, 2024.

[15] "Leveraging Co-Articulated Gloss Dictionary for Fluid Sign Language
Production," OpenReview, 2025.

[16] "Automatic generation of a 3D sign language avatar on AR glasses
given 2D videos of human signers," Academia.edu. [Online]. Available:
https://www.academia.edu/59953595

[17] A. Balayn et al., "Data-driven development of Virtual Sign Language
Communication Agents," in *Proc. 27th IEEE International Symposium on
Robot and Human Interactive Communication (RO-MAN)*, 2018.

[18] M. Schröder and J. Trouvain, "The German text-to-speech synthesis
system MARY: A tool for research, development and teaching,"
*International Journal of Speech Technology*, vol. 6, pp. 365–377, 2003.

[19] "Text/Speech-Driven Full-Body Animation," arXiv:2205.15573, 2022.

[20] M. Kipp, A. Heloir, and Q. Nguyen, "Sign Language Avatars: Animation
and Comprehensibility," in *Intelligent Virtual Agents*, Springer, 2011,
doi: 10.1007/978-3-642-23974-8_13.

[21] "MMS Player: an open source software for parametric data-driven
animation of Sign Language avatars," arXiv:2507.16463, 2025.

---

*Note on reference verification: references [1], [3], [8], [11], [16],
[13], [15], [19], [21] were located via web search during Module 12 and
their titles/venues/URLs are as found; some (particularly non-peer-reviewed
preprints, student project papers, and aggregator listings) may need
formatting or completeness checks against the original publisher before
inclusion in a formal submission. References [2], [4], [6], [7], [14],
[17], [18], [20] correspond to more clearly identifiable peer-reviewed
venues (IET, ACM, Springer, CVPR, Elsevier) and include DOIs where found.*
