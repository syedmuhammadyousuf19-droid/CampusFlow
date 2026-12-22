# Classroom storage

CampusFlow opens without a login. Everyone can add, edit and delete fictional records using the same workflow. The app validates a snapshot and saves it in local storage on the device under the app origin. Wait for **Saved in this browser** before leaving. The same browser profile usually restores the saved data after a reload. Opening another browser or device starts an independent campus. People sharing the same browser profile can see and change each other's data.

- Under **Session tools**, use **Export session** for a JSON backup and **Import session** to transfer a snapshot. Import replaces the current campus after validation.
- Use **Reset demo → Restore sample records** to start over. Undo and redo work in the current Streamlit session.
- If a second tab changes the snapshot, export your work before refreshing. Avoid concurrent edits. Browser version checks are best effort.
- Browser privacy settings, private windows, embedded browsers, clearing site data or changing the app origin can block or remove storage. The app warns if the write fails. A local save is not a permanent backup.
- The limit is 2 MB per snapshot. Only use fictional data. No real money is accepted.

## Separate database

A dedicated Supabase project was provisioned and seeded with fictional sample records. The public app does not connect to it. Its shared table denies anonymous access. The migration and Python adapter illustrate role-based policies and revision checks for a separate authenticated deployment. No credentials are required by the classroom app. There is no cross-device synchronization.

## Verification

Run the Python suite with `python -m pytest -q`. To test the classroom workflow, add a student, wait for the saved indicator and reload. Open a second browser profile and delete a student. Reload both and compare counts. The first profile should retain its addition. Export a copy before clearing site data.

The optional SQL policy test in tests/storage.mjs uses an in-memory PostgreSQL engine with simulated JWT claims. Install @electric-sql/pglite in a temporary directory, copy that test into the directory and run it with Node from the repository root.
