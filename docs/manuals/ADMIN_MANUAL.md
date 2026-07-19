# Administrator Manual

Administrators have every capability a regular user has, plus the **Admin**
navigation item (visible only to accounts with `role: admin`).

## Becoming an Administrator

The seeded demo account `admin` / `Admin@123` has the admin role out of the
box (see `database/seed_data.sql`). To promote another account, an existing
admin can do so from **Admin → Users → Promote** (see below), or directly
in the database:

```sql
UPDATE users SET role = 'admin' WHERE username = 'someuser';
```

## Admin Dashboard — Overview Tab

Shows system-wide stats: total users, total translations, average
confidence across all users, and the count of feedback entries not yet
reviewed.

## Admin Dashboard — Users Tab

Lists every registered user. For each:
- **Promote / Demote** — toggles between `user` and `admin` roles
- **Activate / Deactivate** — a deactivated account cannot log in (existing
  sessions remain valid until their token expires, since deactivation
  doesn't retroactively revoke already-issued JWTs — for immediate effect,
  also ask the user to log out, or wait out the 30-minute access-token window)

Every role/status change is written to the audit log automatically.

## Admin Dashboard — Audit Log Tab

A chronological list of every administrative action: who did it, what
action, what it targeted, and when. This is append-only through the
application — there is no delete/edit endpoint for audit log entries by
design, so it remains a trustworthy record.

## Admin Dashboard — Sign Dictionary Tab

The sign dictionary maps ISL gloss tokens (e.g. `HOSPITAL`, `WHERE`) to
animation clips. To add a new sign:

1. You need an existing `animation_clip_id` — new animation clips
   themselves are added via `avatar/generate_clips.py` (see
   `docs/manuals/INSTALLATION_GUIDE.md` and `docs/SDD.md` §5) since clip
   keyframe data isn't editable through the UI (it's a data-driven
   procedural asset, not a database blob meant for hand-editing).
2. Fill in the **Gloss Token** (uppercase, e.g. `AIRPORT`), pick a
   **Category** from the 14 supported categories, and enter the
   **Animation Clip ID**.
3. Click **Add Entry**.

Entries can also be deleted (but not directly edited beyond what the form
supports — for bigger changes, delete and re-add).

**Categories**: alphabet, number, greeting, education, healthcare,
government, emergency, transportation, shopping, food, daily_conversation,
question, command, common_sentence.

## Reviewing Feedback

Feedback submitted by users doesn't automatically appear in a dedicated
admin inbox in the current UI — check the **Overview** tab's "Unreviewed
Feedback" count, then use the API directly
(`PATCH /api/feedback/<id>/review`, documented in
`docs/API_DOCUMENTATION.md`) or Swagger UI (`/api/docs/`) to mark entries
reviewed. *(A dedicated admin feedback-triage page is a natural next
addition — noted in `docs/MAINTENANCE_GUIDE.md`.)*

## Global Analytics

`GET /api/analytics/global` (surfaced in the Overview tab) aggregates
across all users: total translations, average confidence, language and
gloss-source breakdowns, and the most common gloss tokens system-wide —
useful for spotting which signs are used most and where the dictionary
might need expansion.

## Security Notes for Admins

- Every admin action is rate-limited the same as regular user actions
  (no special exemption) — see `SECURITY.md`.
- Admin sessions use the same JWT expiry as regular users (30 min access /
  7 day refresh); there's no extended "remember me" for admin accounts.
- Deactivating your own admin account is possible through the API and will
  lock you out — be careful, and keep at least one other active admin account.
