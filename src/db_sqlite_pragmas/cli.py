"""CLI for db-sqlite-pragmas."""

from __future__ import annotations

import argparse
import json
import sqlite3

from . import __version__
from .core import apply_pragmas, describe_profile, health_report


def build_parser():
    p = argparse.ArgumentParser(prog="db-sqlite-pragmas", description="SQLite pragma health.")
    p.add_argument("--db", default=":memory:")
    p.add_argument("--diagnose", action="store_true")
    p.add_argument("--json", action="store_true")
    p.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    return p


def main(argv=None):
    args = build_parser().parse_args(argv)
    conn = sqlite3.connect(args.db)
    applied = apply_pragmas(conn)
    if args.diagnose:
        result = {"applied": applied, "health": health_report(conn)}
    else:
        result = {"applied": applied, **describe_profile()}
    conn.close()
    print(json.dumps(result, indent=2) if args.json else result)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
