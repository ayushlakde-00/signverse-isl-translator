-- ============================================================
-- ISL Translator — Seed Data
-- Demo credentials (dev/demo use only — rotate before any real deployment):
--   admin  / Admin@123
--   demo   / User@123
-- ============================================================

INSERT INTO users
    (username, email, password_hash, role, is_active, preferred_input_language,
     ui_theme, avatar_theme, avatar_speed, accessibility_options, created_at, updated_at)
VALUES
    ('admin', 'admin@isltranslator.dev',
     '$2b$12$nxIHYxQ/dbZjDDpZe39kBujJh0ZD5MuqKqClRcQLI8Ew5VouWj/Im',
     'admin', TRUE, 'en', 'dark', 'default', 1.0, JSON_OBJECT(), NOW(6), NOW(6)),
    ('demo_user', 'demo@isltranslator.dev',
     '$2b$12$NE4Vkp7OqTJdUGFZPVcsgeFShVV6twIJdGQGoP.ypvwLVXR7xEggW',
     'user', TRUE, 'en', 'light', 'default', 1.0,
     JSON_OBJECT('high_contrast', false, 'large_text', false, 'reduce_motion', false),
     NOW(6), NOW(6));

-- ------------------------------------------------------------
-- Animation clips (keyframe_data is intentionally compact here —
-- Module 6 generates the full rig-accurate JSON programmatically;
-- these rows are placeholders sufficient to seed the dictionary FK
-- and let Module 5's APIs be tested end-to-end before Module 6 lands).
-- ------------------------------------------------------------
INSERT INTO animation_clips (name, duration_ms, loopable, keyframe_data, created_at, updated_at) VALUES
('CLIP_HELLO',      900, FALSE, JSON_OBJECT('bones', JSON_OBJECT()), NOW(6), NOW(6)),
('CLIP_THANK_YOU',  900, FALSE, JSON_OBJECT('bones', JSON_OBJECT()), NOW(6), NOW(6)),
('CLIP_PLEASE',     800, FALSE, JSON_OBJECT('bones', JSON_OBJECT()), NOW(6), NOW(6)),
('CLIP_YES',        600, FALSE, JSON_OBJECT('bones', JSON_OBJECT()), NOW(6), NOW(6)),
('CLIP_NO',         600, FALSE, JSON_OBJECT('bones', JSON_OBJECT()), NOW(6), NOW(6)),
('CLIP_HOSPITAL',  1000, FALSE, JSON_OBJECT('bones', JSON_OBJECT()), NOW(6), NOW(6)),
('CLIP_DOCTOR',     900, FALSE, JSON_OBJECT('bones', JSON_OBJECT()), NOW(6), NOW(6)),
('CLIP_HELP',       800, FALSE, JSON_OBJECT('bones', JSON_OBJECT()), NOW(6), NOW(6)),
('CLIP_EMERGENCY', 1000, FALSE, JSON_OBJECT('bones', JSON_OBJECT()), NOW(6), NOW(6)),
('CLIP_SCHOOL',     900, FALSE, JSON_OBJECT('bones', JSON_OBJECT()), NOW(6), NOW(6)),
('CLIP_WHERE',      700, FALSE, JSON_OBJECT('bones', JSON_OBJECT()), NOW(6), NOW(6)),
('CLIP_WHAT',       700, FALSE, JSON_OBJECT('bones', JSON_OBJECT()), NOW(6), NOW(6)),
('CLIP_YOU',        500, FALSE, JSON_OBJECT('bones', JSON_OBJECT()), NOW(6), NOW(6)),
('CLIP_I_ME',       500, FALSE, JSON_OBJECT('bones', JSON_OBJECT()), NOW(6), NOW(6)),
('CLIP_WANT',       700, FALSE, JSON_OBJECT('bones', JSON_OBJECT()), NOW(6), NOW(6)),
('CLIP_FOOD',       700, FALSE, JSON_OBJECT('bones', JSON_OBJECT()), NOW(6), NOW(6)),
('CLIP_WATER',      600, FALSE, JSON_OBJECT('bones', JSON_OBJECT()), NOW(6), NOW(6)),
('CLIP_BUS',        800, FALSE, JSON_OBJECT('bones', JSON_OBJECT()), NOW(6), NOW(6)),
('CLIP_STOP',       600, FALSE, JSON_OBJECT('bones', JSON_OBJECT()), NOW(6), NOW(6)),
('CLIP_IDLE',      2000, TRUE,  JSON_OBJECT('bones', JSON_OBJECT()), NOW(6), NOW(6)),
('CLIP_ALPHA_A', 400, FALSE, JSON_OBJECT('bones', JSON_OBJECT()), NOW(6), NOW(6)),
('CLIP_ALPHA_B', 400, FALSE, JSON_OBJECT('bones', JSON_OBJECT()), NOW(6), NOW(6)),
('CLIP_ALPHA_C', 400, FALSE, JSON_OBJECT('bones', JSON_OBJECT()), NOW(6), NOW(6));

-- ------------------------------------------------------------
-- Sign dictionary — sample coverage across every required category.
-- Module 4 (NLP pipeline) will ship a much larger CSV import for this
-- table (hundreds of entries); this seed proves the schema + relationships.
-- ------------------------------------------------------------
INSERT INTO sign_dictionary (gloss_token, category, animation_clip_id, description, synonyms, created_at, updated_at) VALUES
('HELLO',      'greeting',           (SELECT id FROM animation_clips WHERE name='CLIP_HELLO'),
    'Standard ISL greeting sign', JSON_ARRAY('hi', 'hey'), NOW(6), NOW(6)),
('THANK-YOU',  'greeting',           (SELECT id FROM animation_clips WHERE name='CLIP_THANK_YOU'),
    'Gratitude expression', JSON_ARRAY('thanks', 'thank you'), NOW(6), NOW(6)),
('PLEASE',     'greeting',           (SELECT id FROM animation_clips WHERE name='CLIP_PLEASE'),
    'Polite request marker', JSON_ARRAY(), NOW(6), NOW(6)),
('YES',        'daily_conversation', (SELECT id FROM animation_clips WHERE name='CLIP_YES'),
    'Affirmation', JSON_ARRAY('yeah', 'yep'), NOW(6), NOW(6)),
('NO',         'daily_conversation', (SELECT id FROM animation_clips WHERE name='CLIP_NO'),
    'Negation', JSON_ARRAY('nope'), NOW(6), NOW(6)),
('HOSPITAL',   'healthcare',         (SELECT id FROM animation_clips WHERE name='CLIP_HOSPITAL'),
    'Medical facility', JSON_ARRAY('clinic'), NOW(6), NOW(6)),
('DOCTOR',     'healthcare',         (SELECT id FROM animation_clips WHERE name='CLIP_DOCTOR'),
    'Medical professional', JSON_ARRAY('physician'), NOW(6), NOW(6)),
('HELP',       'emergency',          (SELECT id FROM animation_clips WHERE name='CLIP_HELP'),
    'Request for assistance', JSON_ARRAY('assist'), NOW(6), NOW(6)),
('EMERGENCY',  'emergency',          (SELECT id FROM animation_clips WHERE name='CLIP_EMERGENCY'),
    'Urgent situation marker', JSON_ARRAY('urgent'), NOW(6), NOW(6)),
('SCHOOL',     'education',          (SELECT id FROM animation_clips WHERE name='CLIP_SCHOOL'),
    'Educational institution', JSON_ARRAY('college'), NOW(6), NOW(6)),
('WHERE',      'question',           (SELECT id FROM animation_clips WHERE name='CLIP_WHERE'),
    'WH-question marker (ISL places question sign at sentence end)', JSON_ARRAY(), NOW(6), NOW(6)),
('WHAT',       'question',           (SELECT id FROM animation_clips WHERE name='CLIP_WHAT'),
    'WH-question marker', JSON_ARRAY(), NOW(6), NOW(6)),
('YOU',        'daily_conversation', (SELECT id FROM animation_clips WHERE name='CLIP_YOU'),
    'Second person pronoun', JSON_ARRAY('your'), NOW(6), NOW(6)),
('I-ME',       'daily_conversation', (SELECT id FROM animation_clips WHERE name='CLIP_I_ME'),
    'First person pronoun', JSON_ARRAY('i', 'me', 'my'), NOW(6), NOW(6)),
('WANT',       'daily_conversation', (SELECT id FROM animation_clips WHERE name='CLIP_WANT'),
    'Desire/request verb', JSON_ARRAY('need'), NOW(6), NOW(6)),
('FOOD',       'food',               (SELECT id FROM animation_clips WHERE name='CLIP_FOOD'),
    'Food/meal', JSON_ARRAY('meal', 'eat'), NOW(6), NOW(6)),
('WATER',      'food',               (SELECT id FROM animation_clips WHERE name='CLIP_WATER'),
    'Water/drink', JSON_ARRAY('drink'), NOW(6), NOW(6)),
('BUS',        'transportation',     (SELECT id FROM animation_clips WHERE name='CLIP_BUS'),
    'Bus vehicle', JSON_ARRAY(), NOW(6), NOW(6)),
('STOP',       'command',            (SELECT id FROM animation_clips WHERE name='CLIP_STOP'),
    'Stop/halt command', JSON_ARRAY('halt'), NOW(6), NOW(6)),
('A', 'alphabet', (SELECT id FROM animation_clips WHERE name='CLIP_ALPHA_A'), 'Fingerspelled letter A', JSON_ARRAY(), NOW(6), NOW(6)),
('B', 'alphabet', (SELECT id FROM animation_clips WHERE name='CLIP_ALPHA_B'), 'Fingerspelled letter B', JSON_ARRAY(), NOW(6), NOW(6)),
('C', 'alphabet', (SELECT id FROM animation_clips WHERE name='CLIP_ALPHA_C'), 'Fingerspelled letter C', JSON_ARRAY(), NOW(6), NOW(6));

-- ------------------------------------------------------------
-- Demo translation + feedback + favorite + analytics event,
-- so History/Favorites/Feedback/Analytics APIs have real rows on first run.
-- ------------------------------------------------------------
INSERT INTO translations
    (user_id, input_text, input_language, english_text, gloss_text, gloss_tokens,
     unknown_words, gloss_source, confidence_score, animation_sequence, processing_time_ms,
     created_at, updated_at)
VALUES
    ((SELECT id FROM users WHERE username='demo_user'),
     'Where is the hospital?', 'en', 'Where is the hospital?',
     'HOSPITAL WHERE',
     JSON_ARRAY('HOSPITAL', 'WHERE'),
     JSON_ARRAY(),
     'rule_based', 0.92,
     JSON_ARRAY(
        JSON_OBJECT('clip_id', (SELECT id FROM animation_clips WHERE name='CLIP_HOSPITAL'), 'duration_ms', 1000, 'blend_ms', 150),
        JSON_OBJECT('clip_id', (SELECT id FROM animation_clips WHERE name='CLIP_WHERE'), 'duration_ms', 700, 'blend_ms', 150)
     ),
     185, NOW(6), NOW(6));

INSERT INTO favorites (user_id, translation_id, label, created_at, updated_at) VALUES
((SELECT id FROM users WHERE username='demo_user'),
 (SELECT id FROM translations LIMIT 1),
 'Useful emergency phrase', NOW(6), NOW(6));

INSERT INTO feedback
    (translation_id, user_id, is_correct, corrected_gloss, missing_sign_word,
     reported_animation_issue, comment, reviewed, created_at, updated_at)
VALUES
((SELECT id FROM translations LIMIT 1),
 (SELECT id FROM users WHERE username='demo_user'),
 TRUE, NULL, NULL, FALSE, 'Matches what I learned in ISL class.', FALSE, NOW(6), NOW(6));

INSERT INTO analytics_events (user_id, event_type, metadata_json, created_at, updated_at) VALUES
((SELECT id FROM users WHERE username='demo_user'), 'translation_created',
 JSON_OBJECT('input_language', 'en', 'confidence_score', 0.92), NOW(6), NOW(6)),
((SELECT id FROM users WHERE username='demo_user'), 'login',
 JSON_OBJECT('method', 'password'), NOW(6), NOW(6));
