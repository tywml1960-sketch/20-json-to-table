"""CLI: JSON in (file or stdin), table out."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from .convert import to_csv, to_markdown


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="json-table", description="JSON → جدول")
    parser.add_argument("file", nargs="?", help="ملف JSON (أو stdin)")
    parser.add_argument("--format", choices=["markdown", "csv"], default="markdown")
    parser.add_argument("--out")
    args = parser.parse_args(argv)

    if args.file:
        path = Path(args.file)
        if not path.exists():
            print(f"الملف مش موجود: {path}", file=sys.stderr)
            return 2
        text = path.read_text(encoding="utf-8")
    else:
        text = sys.stdin.read()

    try:
        payload = json.loads(text)
        output = to_markdown(payload) if args.format == "markdown" else to_csv(payload)
    except (json.JSONDecodeError, ValueError) as exc:
        print(f"JSON غير صالح: {exc}", file=sys.stderr)
        return 1

    if args.out:
        Path(args.out).write_text(output + "\n", encoding="utf-8")
        print(f"اتكتب في {args.out}")
    else:
        print(output)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
