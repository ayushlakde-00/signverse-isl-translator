-- ============================================================
-- ISL Translator — Database Schema (MySQL 8.x)
-- Mirrors backend/app/models/*.py exactly. This file is executed
-- automatically by the `db` service in docker-compose.yml on first boot
-- (mounted into /docker-entrypoint-initdb.d/).
-- For SQLite dev, Flask-Migrate generates the equivalent from the models
-- instead of this file (see backend/migrations/).
-- ============================================================

SET NAMES utf8mb4;
SET FOREIGN_KEY_CHECKS = 0;

-- ------------------------------------------------------------
-- users
-- ------------------------------------------------------------
CREATE TABLE IF NOT EXISTS users (
    id                      INT AUTO_INCREMENT PRIMARY KEY,
    username                VARCHAR(50)  NOT NULL UNIQUE,
    email                   VARCHAR(120) NOT NULL UNIQUE,
    password_hash           VARCHAR(255) NOT NULL,
    role                    VARCHAR(20)  NOT NULL DEFAULT 'user',
    is_active               BOOLEAN      NOT NULL DEFAULT TRUE,
    preferred_input_language VARCHAR(10) NOT NULL DEFAULT 'en',
    ui_theme                VARCHAR(10)  NOT NULL DEFAULT 'light',
    avatar_theme            VARCHAR(20)  NOT NULL DEFAULT 'default',
    avatar_speed            FLOAT        NOT NULL DEFAULT 1.0,
    accessibility_options   JSON         NOT NULL,
    failed_login_attempts   INT          NOT NULL DEFAULT 0,
    locked_until            DATETIME(6),
    created_at              DATETIME(6)  NOT NULL,
    updated_at              DATETIME(6)  NOT NULL,
    CONSTRAINT ck_avatar_speed_range CHECK (avatar_speed >= 0.25 AND avatar_speed <= 3.0),
    CONSTRAINT ck_role_valid CHECK (role IN ('user','admin')),
    INDEX ix_users_username (username),
    INDEX ix_users_email (email)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- ------------------------------------------------------------
-- animation_clips  (created before sign_dictionary — FK dependency)
-- ------------------------------------------------------------
CREATE TABLE IF NOT EXISTS animation_clips (
    id             INT AUTO_INCREMENT PRIMARY KEY,
    name           VARCHAR(100) NOT NULL UNIQUE,
    duration_ms    INT          NOT NULL DEFAULT 800,
    loopable       BOOLEAN      NOT NULL DEFAULT FALSE,
    keyframe_data  JSON         NOT NULL,
    created_at     DATETIME(6)  NOT NULL,
    updated_at     DATETIME(6)  NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- ------------------------------------------------------------
-- sign_dictionary
-- ------------------------------------------------------------
CREATE TABLE IF NOT EXISTS sign_dictionary (
    id                 INT AUTO_INCREMENT PRIMARY KEY,
    gloss_token        VARCHAR(100) NOT NULL UNIQUE,
    category           VARCHAR(30)  NOT NULL,
    animation_clip_id  INT          NOT NULL,
    description        VARCHAR(255),
    synonyms           JSON         NOT NULL,
    created_at         DATETIME(6)  NOT NULL,
    updated_at         DATETIME(6)  NOT NULL,
    CONSTRAINT ck_sign_category_valid CHECK (
        category IN ('alphabet','number','greeting','education','healthcare','government',
                      'emergency','transportation','shopping','food','daily_conversation',
                      'question','command','common_sentence')
    ),
    CONSTRAINT fk_sign_dictionary_clip FOREIGN KEY (animation_clip_id)
        REFERENCES animation_clips(id) ON DELETE RESTRICT,
    INDEX ix_sign_dictionary_token (gloss_token),
    INDEX ix_sign_dictionary_category (category)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- ------------------------------------------------------------
-- translations
-- ------------------------------------------------------------
CREATE TABLE IF NOT EXISTS translations (
    id                  INT AUTO_INCREMENT PRIMARY KEY,
    user_id             INT NOT NULL,
    input_text          TEXT NOT NULL,
    input_language      VARCHAR(10) NOT NULL,
    english_text        TEXT NOT NULL,
    gloss_text          TEXT NOT NULL,
    gloss_tokens        JSON NOT NULL,
    unknown_words       JSON NOT NULL,
    gloss_source        VARCHAR(20) NOT NULL DEFAULT 'rule_based',
    confidence_score    FLOAT NOT NULL DEFAULT 0.0,
    animation_sequence  JSON,
    processing_time_ms  INT,
    created_at          DATETIME(6) NOT NULL,
    updated_at          DATETIME(6) NOT NULL,
    CONSTRAINT ck_confidence_range CHECK (confidence_score >= 0.0 AND confidence_score <= 1.0),
    CONSTRAINT ck_gloss_source_valid CHECK (gloss_source IN ('rule_based','llm_assisted','hybrid')),
    CONSTRAINT fk_translations_user FOREIGN KEY (user_id)
        REFERENCES users(id) ON DELETE CASCADE,
    INDEX ix_translations_user_created (user_id, created_at)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- ------------------------------------------------------------
-- feedback
-- ------------------------------------------------------------
CREATE TABLE IF NOT EXISTS feedback (
    id                        INT AUTO_INCREMENT PRIMARY KEY,
    translation_id            INT NOT NULL,
    user_id                   INT NOT NULL,
    is_correct                BOOLEAN,
    corrected_gloss           TEXT,
    missing_sign_word         VARCHAR(100),
    reported_animation_issue  BOOLEAN NOT NULL DEFAULT FALSE,
    comment                   TEXT,
    reviewed                  BOOLEAN NOT NULL DEFAULT FALSE,
    created_at                DATETIME(6) NOT NULL,
    updated_at                DATETIME(6) NOT NULL,
    CONSTRAINT fk_feedback_translation FOREIGN KEY (translation_id)
        REFERENCES translations(id) ON DELETE CASCADE,
    CONSTRAINT fk_feedback_user FOREIGN KEY (user_id)
        REFERENCES users(id) ON DELETE CASCADE,
    INDEX ix_feedback_translation (translation_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- ------------------------------------------------------------
-- favorites
-- ------------------------------------------------------------
CREATE TABLE IF NOT EXISTS favorites (
    id              INT AUTO_INCREMENT PRIMARY KEY,
    user_id         INT NOT NULL,
    translation_id  INT NOT NULL,
    label           VARCHAR(100),
    created_at      DATETIME(6) NOT NULL,
    updated_at      DATETIME(6) NOT NULL,
    CONSTRAINT uq_user_translation_favorite UNIQUE (user_id, translation_id),
    CONSTRAINT fk_favorites_user FOREIGN KEY (user_id)
        REFERENCES users(id) ON DELETE CASCADE,
    CONSTRAINT fk_favorites_translation FOREIGN KEY (translation_id)
        REFERENCES translations(id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- ------------------------------------------------------------
-- analytics_events
-- ------------------------------------------------------------
CREATE TABLE IF NOT EXISTS analytics_events (
    id            INT AUTO_INCREMENT PRIMARY KEY,
    user_id       INT,
    event_type    VARCHAR(40) NOT NULL,
    metadata_json JSON NOT NULL,
    created_at    DATETIME(6) NOT NULL,
    updated_at    DATETIME(6) NOT NULL,
    CONSTRAINT fk_analytics_user FOREIGN KEY (user_id)
        REFERENCES users(id) ON DELETE CASCADE,
    INDEX ix_analytics_type_created (event_type, created_at)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- ------------------------------------------------------------
-- audit_logs
-- ------------------------------------------------------------
CREATE TABLE IF NOT EXISTS audit_logs (
    id           INT AUTO_INCREMENT PRIMARY KEY,
    admin_id     INT,
    action       VARCHAR(100) NOT NULL,
    target_type  VARCHAR(50),
    target_id    INT,
    details      JSON NOT NULL,
    ip_address   VARCHAR(45),
    created_at   DATETIME(6) NOT NULL,
    updated_at   DATETIME(6) NOT NULL,
    CONSTRAINT fk_audit_admin FOREIGN KEY (admin_id)
        REFERENCES users(id) ON DELETE SET NULL,
    INDEX ix_audit_admin_created (admin_id, created_at)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- ------------------------------------------------------------
-- token_blocklist
-- ------------------------------------------------------------
CREATE TABLE IF NOT EXISTS token_blocklist (
    id          INT AUTO_INCREMENT PRIMARY KEY,
    jti         VARCHAR(36) NOT NULL UNIQUE,
    token_type  VARCHAR(10) NOT NULL,
    user_id     INT NOT NULL,
    expires_at  DATETIME(6) NOT NULL,
    created_at  DATETIME(6) NOT NULL,
    updated_at  DATETIME(6) NOT NULL,
    CONSTRAINT fk_blocklist_user FOREIGN KEY (user_id)
        REFERENCES users(id) ON DELETE CASCADE,
    INDEX ix_token_blocklist_jti (jti)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

SET FOREIGN_KEY_CHECKS = 1;
