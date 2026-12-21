import sqlite3

import pytest

from db_sqlite_pragmas.core import apply_pragmas


def test_rejects_sql_injection_and_dangerous_pragmas():
    conn = sqlite3.connect(":memory:")
    with pytest.raises(ValueError):
        apply_pragmas(conn, {"busy_timeout; DROP TABLE x": 100})
    with pytest.raises(ValueError):
        apply_pragmas(conn, {"journal_mode": "WAL; DROP TABLE x"})
    with pytest.raises(ValueError):
        apply_pragmas(conn, {"writable_schema": "ON"})
