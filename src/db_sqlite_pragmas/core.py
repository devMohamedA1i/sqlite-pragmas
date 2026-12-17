"""SQLite production pragma tuner and health diagnostics."""

from __future__ import annotations

import sqlite3

DEFAULT_PROFILE = {
    "journal_mode": "WAL",
    "synchronous": "NORMAL",
    "busy_timeout": 5000,
    "foreign_keys": "ON",
    "cache_size": -64000,
    "temp_store": "MEMORY",
    "mmap_size": 268435456,
    "wal_autocheckpoint": 1000,
}


def _int_value(raw):
    try:
        return int(raw)
    except (TypeError, ValueError):
        return raw


def apply_pragmas(conn, profile=None):
    profile = {**DEFAULT_PROFILE, **(profile or {})}
    applied = {}
    for name, value in profile.items():
        sql_value = value if isinstance(value, str) else str(value)
        # journal_mode returns a row; others are fire-and-forget sets
        if name == "journal_mode":
            row = conn.execute(f"PRAGMA journal_mode={sql_value}").fetchone()
            applied[name] = row[0] if row else sql_value
        else:
            conn.execute(f"PRAGMA {name}={sql_value}")
            row = conn.execute(f"PRAGMA {name}").fetchone()
            applied[name] = _int_value(row[0]) if row else sql_value
    conn.commit()
    return applied


def health_report(conn):
    def pragma(name):
        row = conn.execute(f"PRAGMA {name}").fetchone()
        return row[0] if row else None

    integrity = conn.execute("PRAGMA integrity_check").fetchone()
    fk_violations = len(conn.execute("PRAGMA foreign_key_check").fetchall())
    encoding = pragma("encoding")
    page_count = pragma("page_count")
    page_size = pragma("page_size")
    freelist = pragma("freelist_count")
    issues = []
    if integrity and integrity[0] != "ok":
        issues.append(f"integrity_check: {integrity[0]}")
    if fk_violations:
        issues.append(f"{fk_violations} foreign key violations")
    if (pragma("journal_mode") or "").lower() not in {"wal", "delete"}:
        issues.append("journal_mode is neither wal nor delete")
    return {
        "integrity": integrity[0] if integrity else None,
        "foreign_key_violations": fk_violations,
        "journal_mode": pragma("journal_mode"),
        "synchronous": pragma("synchronous"),
        "encoding": encoding,
        "page_count": page_count,
        "page_size": page_size,
        "freelist_count": freelist,
        "database_bytes": (page_count or 0) * (page_size or 0),
        "issues": issues,
        "ok": not issues,
    }


def tuned_connection(path=":memory:", profile=None):
    conn = sqlite3.connect(str(path))
    apply_pragmas(conn, profile)
    return conn


def describe_profile(profile=None):
    merged = {**DEFAULT_PROFILE, **(profile or {})}
    return {"profile": merged, "pragma_count": len(merged)}
