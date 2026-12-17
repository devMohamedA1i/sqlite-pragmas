import json

from db_sqlite_pragmas import health_report, tuned_connection
from db_sqlite_pragmas.cli import main


def test_tuned_connection_applies_wal():
    conn = tuned_connection()
    try:
        mode = conn.execute("PRAGMA journal_mode").fetchone()[0]
        assert str(mode).lower() in {"wal", "memory"}
        fk = conn.execute("PRAGMA foreign_keys").fetchone()[0]
        assert fk == 1
    finally:
        conn.close()


def test_health_report_clean_database(tmp_path):
    db = tmp_path / "health.db"
    conn = tuned_connection(db)
    conn.execute("CREATE TABLE t (id INTEGER PRIMARY KEY)")
    conn.execute("INSERT INTO t VALUES (1)")
    conn.commit()
    report = health_report(conn)
    assert report["ok"] is True
    assert report["integrity"] == "ok"
    assert report["database_bytes"] > 0
    conn.close()


def test_cli(capsys):
    assert main(["--diagnose", "--json"]) == 0
    payload = json.loads(capsys.readouterr().out)
    assert payload["health"]["integrity"] == "ok"
