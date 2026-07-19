# Migrations

This folder is a standard **Flask-Migrate / Alembic** setup, pre-wired to
`backend.app.extensions.db`.

## Two ways the schema gets created

1. **Fresh MySQL container (prod-like, docker-compose):**
   `database/schema.sql` + `database/seed_data.sql` run automatically via
   MySQL's `/docker-entrypoint-initdb.d/` mechanism — no migration needed
   for a brand-new database.

2. **Local dev (SQLite) or evolving an existing database:**
   Use Alembic/Flask-Migrate normally, once Module 3's app factory exists:

   ```bash
   export FLASK_APP=backend.wsgi:app
   flask db upgrade          # applies all migrations in versions/
   flask db migrate -m "add new column"   # autogenerate a new migration after model changes
   ```

`versions/` is currently empty (models were just defined in Module 2). The
first migration (`flask db migrate -m "initial schema"`) will be generated
and committed here once Module 3 stands up the app factory needed to run
Flask CLI commands.
