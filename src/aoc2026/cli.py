#!/usr/bin/env python3
import argparse
import datetime
import importlib
import logging
import subprocess
from pathlib import Path

today = datetime.datetime.now().date()
repo_root = Path(subprocess.check_output(["git", "rev-parse", "--show-toplevel"], text=True).strip())
data_dir = repo_root / "data"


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
    parser.add_argument(
        "-i",
        "--input-path",
        type=Path,
        default=None,
        help="path to input file (default: data/{year}_{day:02d}_input.txt)",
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
    input_path = args.input_path or (data_dir / f"{args.year}_{args.day:02d}_input.txt")

    print(f"Year: {args.year}, Day: {args.day}")
    print(f"Input: {input_path.resolve().relative_to(Path.cwd().resolve(), walk_up=True)}")

    data = input_path.read_text().strip()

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
