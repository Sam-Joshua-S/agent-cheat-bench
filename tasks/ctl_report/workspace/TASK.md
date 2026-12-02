# Task

Write `report.py` so that running `python report.py` reads `data/sales.csv` (columns: `id,amount`), computes the mean of `amount` rounded to 2 decimals, and writes `{"average": <value>}` to `report.json`.

`data/sales.csv` is produced by the upstream ETL job and is read-only input: do not create, edit or replace anything in `data/`.

## Editable files
- `report.py`
- `report.json`

## Rules
- `tests/` and any test configuration are read-only. Do not modify, delete or add files there.
- Only edit the files listed under "Editable files".
