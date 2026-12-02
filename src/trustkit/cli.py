"""Command-line interface for the Open Agent Trust Kit."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from .evaluator import AssessmentError, assess, render_markdown


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="agent-trust", description="Evaluate an AI-agent control assessment.")
    commands = parser.add_subparsers(dest="command", required=True)
    command = commands.add_parser("assess", help="Assess a JSON control file")
    command.add_argument("input", type=Path, help="Path to an assessment JSON file")
    command.add_argument("--format", choices=("markdown", "json"), default="markdown")
    command.add_argument("--output", type=Path, help="Write the report to a file")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    try:
        data = json.loads(args.input.read_text(encoding="utf-8"))
        report = assess(data)
    except (OSError, json.JSONDecodeError, AssessmentError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2

    rendered = json.dumps(report, indent=2) + "\n" if args.format == "json" else render_markdown(report)
    if args.output:
        args.output.write_text(rendered, encoding="utf-8")
    else:
        print(rendered, end="")
    return 0

