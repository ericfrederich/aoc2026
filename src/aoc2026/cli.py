#!/usr/bin/env python3
import argparse
import datetime
import importlib
import logging
import subprocess
from pathlib import Path

from aoc2026.utils import load_answers_yaml

today = datetime.datetime.now().date()
repo_root = Path(subprocess.check_output(["git", "rev-parse", "--show-toplevel"], text=True).strip())
data_dir = repo_root / "data"


def load_yaml_input(spec: str) -> tuple[Path, str, str, str]:
    parts = spec.rsplit(":", 2)
    if len(parts) != 3 or not all(parts):
        raise ValueError(f"Invalid --yaml-input format (expected path:key:name): {spec!r}")
    yaml_path_str, key, test_name = parts
    yaml_path = Path(yaml_path_str)

    doc = load_answers_yaml(yaml_path)
    if not isinstance(doc, dict) or key not in doc:
        available = list(doc.keys()) if isinstance(doc, dict) else []
        raise ValueError(f"Key {key!r} not found in {yaml_path} (available: {available})")

    cases = doc[key]
    if not isinstance(cases, list):
        raise ValueError(f"Expected list under key {key!r} in {yaml_path}")

    for idx, case in enumerate(cases):
        case_name = case.get("name") or f"case-{idx:02d}"
        if case_name == test_name:
            return yaml_path, key, test_name, str(case["input"]).strip()

    available_names = [case.get("name") or f"case-{idx:02d}" for idx, case in enumerate(cases)]
    raise ValueError(f"Test {test_name!r} not found under key {key!r} in {yaml_path} (available: {available_names})")


def cli_main(argv=None):
    parser = argparse.ArgumentParser(description="Run Advent of Code solutions.")
    parser.add_argument(
        "-y",
        "--year",
        type=int,
        default=2026,
        help="year to run (default: %(default)s)",
    )
    parser.add_argument(
        "-d",
        "--day",
        type=int,
        default=today.day,
        help="day to run (default: today's day, %(default)s)",
    )
    parser.add_argument(
        "-p",
        "--part",
        dest="parts",
        type=int,
        action="append",
        choices=[1, 2],
        default=None,
        help="part to run; may be repeated (default: [1, 2])",
    )
    input_group = parser.add_mutually_exclusive_group()
    input_group.add_argument(
        "-i",
        "--input-path",
        type=Path,
        default=None,
        help="path to input file (default: data/{year}_{day:02d}_input.txt)",
    )
    input_group.add_argument(
        "-Y",
        "--yaml-input",
        type=str,
        default=None,
        help="yaml answer input as path:key:name (e.g. data/2026_06.answers.yaml:part_1:sample-00)",
    )
    parser.add_argument(
        "--log-level",
        type=str.upper,
        choices=["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"],
        default="WARNING",
        help="logging level (default: %(default)s)",
    )
    args = parser.parse_args(argv)

    logging.basicConfig(level=args.log_level)

    parts = args.parts or [1, 2]

    if args.yaml_input is not None:
        try:
            yaml_path, key, test_name, data = load_yaml_input(args.yaml_input)
        except ValueError as exc:
            parser.error(str(exc))
        rel_path = yaml_path.resolve().relative_to(Path.cwd().resolve(), walk_up=True)
        input_label = f"{rel_path}:{key}:{test_name}"
    else:
        input_path = args.input_path or (data_dir / f"{args.year}_{args.day:02d}_input.txt")
        input_label = str(input_path.resolve().relative_to(Path.cwd().resolve(), walk_up=True))
        data = input_path.read_text().strip()

    print(f"Year: {args.year}, Day: {args.day}")
    print(f"Input: {input_label}")

    day_module = importlib.import_module(f"aoc{args.year}.day_{args.day:02d}")
    for part_num in parts:
        part_func = getattr(day_module, f"part_{part_num}", None)
        if part_func is None:
            print(f"Part {part_num}: not implemented")
            continue
        result = part_func(data)
        print(f"Part {part_num}: {result}")


if __name__ == "__main__":
    cli_main()
