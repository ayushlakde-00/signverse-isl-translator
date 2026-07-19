# Class Diagram — Core Domain Models

```mermaid
classDiagram
    class User {
        +int id
        +string username
        +string email
        -string password_hash
        +string role
        +bool is_active
        +float avatar_speed
        +int failed_login_attempts
        +datetime locked_until
        +set_password(plain)
        +check_password(plain) bool
        +is_locked() bool
        +register_failed_login()
        +register_successful_login()
    }

    class Translation {
        +int id
        +int user_id
        +string input_text
        +string input_language
        +string english_text
        +string gloss_text
        +json gloss_tokens
        +string gloss_source
        +float confidence_score
        +json animation_sequence
    }

    class Feedback {
        +int id
        +int translation_id
        +int user_id
        +bool is_correct
        +string corrected_gloss
        +bool reported_animation_issue
        +bool reviewed
    }

    class Favorite {
        +int id
        +int user_id
        +int translation_id
        +string label
    }

    class SignDictionaryEntry {
        +int id
        +string gloss_token
        +string category
        +int animation_clip_id
        +json synonyms
    }

    class AnimationClip {
        +int id
        +string name
        +int duration_ms
        +bool loopable
        +json keyframe_data
    }

    class AuditLog {
        +int id
        +int admin_id
        +string action
        +string target_type
        +json details
    }

    class GlossEngine {
        <<service, ai/gloss/engine.py>>
        +generate_gloss(text) HybridGlossResult
    }

    class DictionaryService {
        <<service, backend/app/services>>
        +match_gloss_to_animations(tokens) DictionaryMatchResult
    }

    User "1" --> "*" Translation : creates
    User "1" --> "*" Feedback : submits
    User "1" --> "*" Favorite : saves
    Translation "1" --> "*" Feedback : receives
    Translation "1" --> "*" Favorite : favorited as
    AnimationClip "1" --> "*" SignDictionaryEntry : rendered by
    Translation ..> GlossEngine : uses
    Translation ..> DictionaryService : uses
```
