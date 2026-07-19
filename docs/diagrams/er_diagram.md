# Entity-Relationship Diagram

Rendered form of `database/schema.sql`. Paste this block into any Mermaid-
compatible viewer (GitHub markdown, Mermaid Live Editor, docs site) to get
the visual diagram for the SDD/report.

```mermaid
erDiagram
    USERS ||--o{ TRANSLATIONS : "creates"
    USERS ||--o{ FEEDBACK : "submits"
    USERS ||--o{ FAVORITES : "saves"
    USERS ||--o{ ANALYTICS_EVENTS : "generates"
    USERS ||--o{ AUDIT_LOGS : "performs (as admin)"
    USERS ||--o{ TOKEN_BLOCKLIST : "revokes"

    TRANSLATIONS ||--o{ FEEDBACK : "receives"
    TRANSLATIONS ||--o{ FAVORITES : "is favorited as"

    ANIMATION_CLIPS ||--o{ SIGN_DICTIONARY : "rendered by"

    USERS {
        int id PK
        string username UK
        string email UK
        string password_hash
        string role
        bool is_active
        string preferred_input_language
        string ui_theme
        string avatar_theme
        float avatar_speed
        json accessibility_options
        datetime created_at
        datetime updated_at
    }

    TRANSLATIONS {
        int id PK
        int user_id FK
        text input_text
        string input_language
        text english_text
        text gloss_text
        json gloss_tokens
        json unknown_words
        string gloss_source
        float confidence_score
        json animation_sequence
        int processing_time_ms
        datetime created_at
        datetime updated_at
    }

    FEEDBACK {
        int id PK
        int translation_id FK
        int user_id FK
        bool is_correct
        text corrected_gloss
        string missing_sign_word
        bool reported_animation_issue
        text comment
        bool reviewed
        datetime created_at
        datetime updated_at
    }

    FAVORITES {
        int id PK
        int user_id FK
        int translation_id FK
        string label
        datetime created_at
        datetime updated_at
    }

    SIGN_DICTIONARY {
        int id PK
        string gloss_token UK
        string category
        int animation_clip_id FK
        string description
        json synonyms
        datetime created_at
        datetime updated_at
    }

    ANIMATION_CLIPS {
        int id PK
        string name UK
        int duration_ms
        bool loopable
        json keyframe_data
        datetime created_at
        datetime updated_at
    }

    ANALYTICS_EVENTS {
        int id PK
        int user_id FK
        string event_type
        json metadata_json
        datetime created_at
        datetime updated_at
    }

    AUDIT_LOGS {
        int id PK
        int admin_id FK
        string action
        string target_type
        int target_id
        json details
        string ip_address
        datetime created_at
        datetime updated_at
    }

    TOKEN_BLOCKLIST {
        int id PK
        string jti UK
        string token_type
        int user_id FK
        datetime expires_at
        datetime created_at
        datetime updated_at
    }
```

## Design notes

- **`translations` doubles as history.** There is no separate `history` table —
  the History API paginates/filters this table by `user_id`, which avoids
  data duplication and keeps "recent translations" and "translation history"
  as literally the same source of truth.
- **`sign_dictionary` → `animation_clips` is many-to-one** (`ON DELETE RESTRICT`):
  a clip can't be deleted while a dictionary entry still points to it, which
  prevents orphaned gloss tokens with no animation.
- **Cascade deletes** on `users` → `translations`/`feedback`/`favorites`/
  `analytics_events` (`ON DELETE CASCADE`) so deleting a user's account
  cleans up their data automatically (supports a real "delete my account"
  flow, relevant to the security/privacy section of the SRS).
- **`audit_logs.admin_id`** uses `ON DELETE SET NULL` instead of CASCADE —
  audit history should survive even if the admin account is later removed.
- **`token_blocklist`** exists specifically so JWT logout is real revocation,
  not just "the client throws the token away."
