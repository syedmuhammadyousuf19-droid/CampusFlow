# Optional Supabase storage

The public demo works without credentials. A fresh session starts from fictional JSON. To retain edits choose **Export session** before refreshing. Cloud sign-in opens a shared campus, so export before switching. A database cannot reconstruct a lost session.

## Set up a separate project

1. Choose an authorized organization and check the free quota before creating a dedicated project. Do not reuse another application's database. Disable public signups in Auth. Create separate confirmed users for the administrator and teacher in the Supabase dashboard.
2. Run [the migration](../supabase/migrations/202612220001_campus.sql) once in the SQL editor. It grants no anonymous access. Enable the Data API for the public schema if necessary.
3. In the privileged SQL editor, assign each user one trusted role by substituting the corresponding Auth user ID below. Run once with admin and once with viewer. Verify the returned UUID. Never use user-editable metadata to assign permissions.

```sql
update auth.users
set raw_app_meta_data = coalesce(raw_app_meta_data, '{}'::jsonb)
  || jsonb_build_object('campus_role', 'admin')
where id = 'REPLACE_WITH_AUTH_USER_UUID'::uuid
returning id;
```

4. Add the project URL and **publishable** key in Streamlit Community Cloud Settings → Secrets or the ignored local .streamlit/secrets.toml. Never supply a service-role key, secret key or database password.

```toml
[supabase]
url = "https://PROJECT_REF.supabase.co"
key = "sb_publishable_REPLACE_ME"
```

5. Sign in as admin under Session tools. First login initializes the empty database with sample records. To migrate a demo snapshot, export it before sign-in and import it after signing in. Import replaces all shared records. Verify with a second session. A teacher signs in with a separate viewer account. They can inspect and export the shared fictional data. Writes are rejected both by the application and by row-level security.
6. Test two sessions editing the same revision. The first update wins. The second must reload cloud data. Confirm a viewer cannot change marks or payments. Check anonymous access is denied before sharing. After role changes, sign out and back in to refresh the JWT.

## Scope

Every save, undo and redo submits a validated snapshot with its previous revision. A stale revision blocks the update. A network timeout can leave the outcome unknown. Reload before retrying. Other sessions must reload to see changes. Sign-out clears local session state. Maintain independent JSON backups. This single-row teaching model has a 2 MB snapshot limit, no real-time subscriptions and no production financial audit trail. Free projects may pause. The automated tests mock the Supabase API. A live database and its permissions still require verification.

## Local policy check

Run `npm install --prefix /tmp/cfpg --ignore-scripts @electric-sql/pglite`, copy `tests/storage.mjs` to that directory, and run `node /tmp/cfpg/storage.mjs` from the repository root. The test uses an in-memory PostgreSQL engine with simulated JWT claims. It checks anonymous denial, unassigned denial, viewer reads, admin writes and stale revisions. It does not connect to a real project.
