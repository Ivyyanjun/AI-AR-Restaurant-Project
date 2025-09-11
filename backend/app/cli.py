from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from .services.export_service import export_all_tables, export_single_table


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Export database tables to JSON")
    subparsers = parser.add_subparsers(dest="command", required=True)

    all_parser = subparsers.add_parser("all", help="Export all tables")
    all_parser.add_argument("--limit", type=int, default=None)
    all_parser.add_argument("--schema", type=str, default=None)
    all_parser.add_argument("--out", type=Path, default=Path("/workspace/backend/data/export_all.json"))

    table_parser = subparsers.add_parser("table", help="Export a single table")
    table_parser.add_argument("table_name", type=str)
    table_parser.add_argument("--limit", type=int, default=None)
    table_parser.add_argument("--schema", type=str, default=None)
    table_parser.add_argument("--out", type=Path, default=Path("/workspace/backend/data/table.json"))

    args = parser.parse_args(argv)

    if args.command == "all":
        data = export_all_tables(limit=args.limit, schema=args.schema)
    else:
        data = export_single_table(args.table_name, limit=args.limit, schema=args.schema)

    args.out.parent.mkdir(parents=True, exist_ok=True)
    with args.out.open("w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

    print(f"Wrote JSON to {args.out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

