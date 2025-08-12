from __future__ import annotations

import argparse
import json
import sys
from typing import Any, Dict

from .pipeline import run_pipeline


def _read_stdin_json() -> Dict[str, Any]:
    data = sys.stdin.read()
    if not data.strip():
        raise SystemExit("No input on STDIN. Expecting JSON payload.")
    try:
        return json.loads(data)
    except Exception as e:
        print(f"Failed to parse JSON from STDIN: {e}", file=sys.stderr)
        raise SystemExit(2)


def cmd_run(_: argparse.Namespace) -> int:
    payload = _read_stdin_json()
    result = run_pipeline(payload)
    sys.stdout.write(json.dumps(result, ensure_ascii=False))
    sys.stdout.flush()
    return 0


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(prog="nifi-synth", description="NiFi Data Synthesis Operator")
    sub = p.add_subparsers(dest="command")

    pr = sub.add_parser("run", help="Run full pipeline. Reads JSON from STDIN; prints JSON to STDOUT.")
    pr.set_defaults(func=cmd_run)

    return p


def main(argv: list[str] | None = None) -> None:
    parser = build_parser()
    args = parser.parse_args(argv)
    if not hasattr(args, "func"):
        parser.print_help()
        raise SystemExit(1)
    code = args.func(args)
    raise SystemExit(code)