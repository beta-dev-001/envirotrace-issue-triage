"""Command-line entry point: python -m envirotrace report SCENARIO."""
import argparse
import json
from pathlib import Path

from .report import run_scenario


def main() -> int:
    parser = argparse.ArgumentParser(description="EnviroTrace station reports")
    commands = parser.add_subparsers(dest="command", required=True)
    report = commands.add_parser("report", help="summarize a scenario")
    report.add_argument("scenario", type=Path)
    report.add_argument("--output", type=Path)
    args = parser.parse_args()
    try:
        result = run_scenario(args.scenario)
    except (OSError, KeyError, TypeError, ValueError) as exc:
        parser.exit(2, f"Report error: {exc}\n")
    output = json.dumps(result, indent=2, allow_nan=False)
    print(output)
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(output + "\n", encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
