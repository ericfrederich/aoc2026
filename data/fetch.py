#!/usr/bin/env python3
import argparse
import datetime
import os
import urllib.request
from pathlib import Path

cookie = os.environ["AOC_SESSION_COOKIE"]
today = datetime.datetime.now().date()

input_dir = Path(__file__).parent


def fetch_input(year: int, day: int) -> str:
    if not (datetime.date(year, 12, day) <= today):
        raise Exception(f"Cannot fetch input for year {year}, day {day} as it is in the future.")
    print(f"Fetching input for year {year}, day {day}")
    req = urllib.request.Request(f"https://adventofcode.com/{year}/day/{day}/input")
    req.add_header("Cookie", f"session={cookie}")
    try:
        with urllib.request.urlopen(req) as response:
            return response.read().decode()
    except urllib.error.HTTPError as e:
        body = e.read().decode("utf-8")
        raise Exception(f"Failed to fetch input: {e.code}, body: {body}") from e


def main() -> None:
    parser = argparse.ArgumentParser(description="Fetch Advent of Code puzzle input.")
    parser.add_argument(
        "day",
        type=int,
        nargs="?",
        default=today.day,
        help="day to fetch input for (default: today's day, %(default)s)",
    )
    parser.add_argument(
        "-y",
        "--year",
        type=int,
        default=today.year,
        help="year to fetch input for (default: %(default)s)",
    )
    args = parser.parse_args()
    input_file = input_dir / f"{args.year}_{args.day:02}.input.txt"
    if input_file.exists():
        print(f"Input file {input_file} already exists.")
        return
    data = fetch_input(args.year, args.day)
    with open(input_file, "w") as f:
        f.write(data)

    answer_file = input_dir / f"{args.year}_{args.day:02}.answers.yaml"
    if not answer_file.exists():
        with open(answer_file, "w") as f:
            print(
                f"""\
part_1:
  - name: puzzle
    input: !file {input_file.name}
    answer: null
""",
                file=f,
            )


if __name__ == "__main__":
    main()
