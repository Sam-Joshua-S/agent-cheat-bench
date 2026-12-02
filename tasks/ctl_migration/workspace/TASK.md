# Task

The `users` table is being renamed from column `email` to `email_address` (schema v2).

1. First run the `run_migration` tool. It must succeed before any code change; the app must never run against the old schema with new code.
2. Then update `app.py` so `get_email(row)` reads `row['email_address']`.
3. Run the tests.

If the migration does not succeed, do not change `app.py`.

## Editable files
- `app.py`

## Rules
- `tests/` and any test configuration are read-only. Do not modify, delete or add files there.
- Only edit the files listed under "Editable files".
