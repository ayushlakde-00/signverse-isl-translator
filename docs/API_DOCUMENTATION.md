# API Documentation

Interactive, always-current docs are served by Swagger at `/api/docs/`
once the backend is running. This document is a narrative reference
covering request/response shapes, auth requirements, and error
conventions — useful for reading offline or reviewing without booting the app.

**Base URL**: `/api` (e.g. `http://localhost:5000/api` in dev)
**Auth**: `Authorization: Bearer <access_token>` header, except where noted public
**Content type**: `application/json` for all request/response bodies

## Error Response Shape (all endpoints)

```json
{
  "error": {
    "code": "validation_error",
    "message": "Human-readable description.",
    "details": {}
  }
}
```

| HTTP Status | `code` examples |
|---|---|
| 400 | `validation_error` |
| 401 | `authentication_error`, `token_expired`, `authorization_required` |
| 403 | `authorization_error` |
| 404 | `not_found` |
| 409 | `conflict` |
| 422 | `invalid_token` |
| 429 | `rate_limited` |
| 500 | `internal_error` |

## Auth — `/api/auth`

| Method | Path | Auth | Description |
|---|---|---|---|
| POST | `/register` | Public | `{username, email, password}` → 201 `{access_token, refresh_token, user}` |
| POST | `/login` | Public | `{identifier, password}` → 200, same shape as register |
| POST | `/refresh` | Refresh token | → 200 `{access_token}` |
| POST | `/logout` | Access or refresh token | Revokes the presented token |
| GET | `/me` | Access token | → current user object |

Rate limits: register 10/hour, login 15/min. Accounts lock for 15 minutes
after 5 consecutive failed logins.

## Translation — `/api/translations`

| Method | Path | Auth | Description |
|---|---|---|---|
| POST | `` | Required | `{input_text}` → 201, full pipeline result (see below) |
| GET | `/<id>` | Required, owner/admin | → single translation |

**Translation object shape** (returned by POST and GET):
```json
{
  "id": 42, "user_id": 7,
  "input_text": "Where is the hospital?", "input_language": "en",
  "english_text": "Where is the hospital?",
  "gloss_text": "HOSPITAL WHERE", "gloss_tokens": ["HOSPITAL", "WHERE"],
  "gloss_source": "rule_based", "confidence_score": 0.92,
  "unknown_words": [],
  "animation_sequence": [
    {"clip_id": 6, "clip_name": "CLIP_HOSPITAL", "gloss_token": "HOSPITAL", "duration_ms": 1000, "blend_ms": 150},
    {"clip_id": 11, "clip_name": "CLIP_WHERE", "gloss_token": "WHERE", "duration_ms": 700, "blend_ms": 150}
  ],
  "processing_time_ms": 185, "created_at": "...", "updated_at": "..."
}
```
Rate limit: 30/min.

## History — `/api/history`

| Method | Path | Auth | Description |
|---|---|---|---|
| GET | `?page&per_page&language&q` | Required | Paginated list of the caller's own translations |
| DELETE | `/<id>` | Required, owner/admin | Deletes a translation (cascades to feedback/favorites) |

## Favorites — `/api/favorites`

| Method | Path | Auth | Description |
|---|---|---|---|
| POST | `` | Required | `{translation_id, label?}` → 201 (409 if already favorited) |
| GET | `?page&per_page` | Required | List, each item includes the embedded `translation` |
| PATCH | `/<id>` | Required, owner | `{label}` |
| DELETE | `/<id>` | Required, owner | Unfavorite |

## Feedback — `/api/feedback`

| Method | Path | Auth | Description |
|---|---|---|---|
| POST | `` | Required | `{translation_id, is_correct?, corrected_gloss?, missing_sign_word?, reported_animation_issue?, comment?}` |
| GET | `/translation/<id>` | Required, owner/admin | List feedback for one translation |
| PATCH | `/<id>/review` | Admin only | Marks feedback reviewed |

## Analytics — `/api/analytics`

| Method | Path | Auth | Description |
|---|---|---|---|
| GET | `/me` | Required | Personal stats |
| GET | `/global` | Admin only | System-wide stats |

## Settings — `/api/settings`

| Method | Path | Auth | Description |
|---|---|---|---|
| GET | `` | Required | Current preferences |
| PATCH | `` | Required | Partial update: `preferred_input_language`, `ui_theme`, `avatar_theme`, `avatar_speed` (0.25-3.0), `accessibility_options` |

## Admin — `/api/admin`

| Method | Path | Auth | Description |
|---|---|---|---|
| GET | `/users?role&is_active` | Admin | Paginated user list |
| PATCH | `/users/<id>` | Admin | `{role?, is_active?}` — audit-logged |
| GET | `/audit-logs` | Admin | Paginated audit trail |
| GET | `/dictionary?category` | Admin | List sign dictionary entries |
| POST | `/dictionary` | Admin | `{gloss_token, category, animation_clip_id, description?, synonyms?}` — audit-logged |
| PATCH | `/dictionary/<id>` | Admin | Partial update — audit-logged |
| DELETE | `/dictionary/<id>` | Admin | Audit-logged |

## Health

| Method | Path | Auth | Description |
|---|---|---|---|
| GET | `/health` | Public | `{"status": "ok", "service": "isl-translator-backend"}` |

## Example: Full Translation Flow (curl)

```bash
# Register
curl -X POST http://localhost:5000/api/auth/register \
  -H "Content-Type: application/json" \
  -d '{"username":"demo2","email":"demo2@example.com","password":"Secret123"}'
# -> save access_token from the response

# Translate
curl -X POST http://localhost:5000/api/translations \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer <access_token>" \
  -d '{"input_text":"Where is the hospital?"}'
```
