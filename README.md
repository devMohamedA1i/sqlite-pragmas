# db-sqlite-pragmas

SQLite production tuner applying WAL, busy timeouts, foreign keys, and cache sizing, plus integrity/FK health diagnostics. A Python package for storage engines, SQLite internals, and caching that runs locally, with a test suite designed to pass completely offline.

## Problem

Default SQLite pragmas are development-grade: rollback journals, no FK enforcement, tiny caches. This tuner applies a production profile and reports health honestly.

## Quickstart

1. Install:

```bash
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
```

2. Diagnose a database:

```bash
db-sqlite-pragmas --db app.db --diagnose --json
```

3. Show the default profile:

```bash
db-sqlite-pragmas --json
```

## Architecture

The profile sets WAL + NORMAL synchronous, 5s busy timeout, FK on, 64MB cache, memory temp store, and mmap. Health runs integrity_check, foreign_key_check, and page/freelist accounting.

## Usage

```python
from db_sqlite_pragmas import tuned_connection, health_report

conn = tuned_connection("app.db")
print(health_report(conn)["ok"])
```

CLI flags: `--db PATH`, `--diagnose`, and `--json`.

## License

Apache-2.0. See [LICENSE](LICENSE).
