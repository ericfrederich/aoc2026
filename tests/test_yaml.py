import importlib
import re
import subprocess
from pathlib import Path

import pytest
from ruamel.yaml import YAML

repo_root = Path(subprocess.check_output(["git", "rev-parse", "--show-toplevel"], text=True).strip())
data_dir = repo_root / "data"


def load_answers_yaml(yaml_path: Path):
    yaml = YAML(typ="safe")

    def file_constructor(loader, node):
        rel_path = loader.construct_scalar(node)
        return (yaml_path.parent / rel_path).read_text()

    yaml.constructor.add_constructor("!file", file_constructor)
    return yaml.load(yaml_path)


def collect_cases():
    for yaml_path in sorted(data_dir.glob("**/*.answers.yaml")):
        match = re.match(r"(?P<year>\d{4})_(?P<day>\d{2})\.answers\.yaml$", yaml_path.name)
        if match is None:
            raise ValueError(f"Invalid answers filename (expected YYYY_DD.answers.yaml): {yaml_path}")
        year = match.group("year")
        day = match.group("day")
        doc = load_answers_yaml(yaml_path) or {}
        for part_name, cases in doc.items():
            for idx, case in enumerate(cases or []):
                case_name = case.get("name") or f"case-{idx:02d}"
                yield (year, day, part_name, case_name, case["input"], case.get("answer"), case.get("timeout"))


@pytest.mark.parametrize(
    ["year", "day", "part_name", "input_data", "expected_answer"],
    [
        pytest.param(
            year,
            day,
            part_name,
            input_data,
            expected_answer,
            id=f"{year}_{day}-{part_name}-{case_name}",
            marks=[pytest.mark.timeout(timeout)] if timeout is not None else [],
        )
        for year, day, part_name, case_name, input_data, expected_answer, timeout in collect_cases()
    ],
)
def test_yaml_answers(year, day, part_name, input_data, expected_answer):
    assert year == "2026"
    module_name = f"aoc{year}.day_{day}"
    try:
        day_module = importlib.import_module(module_name)
    except ModuleNotFoundError as exc:
        if exc.name == module_name:
            pytest.skip(f"{module_name} not implemented")
        raise

    if (func := getattr(day_module, part_name, None)) is None:
        pytest.skip(f"{module_name}.{part_name} not implemented")

    data = str(input_data).strip()
    answer = func(data)
    if expected_answer is None:
        pytest.xfail(f"expected answer not set; got {answer!r}")
    assert str(answer) == str(expected_answer).strip()
