import pytest

from aoc2026.cli import cli_main, load_yaml_input


def test_load_yaml_input_inline(tmp_path):
    yaml_file = tmp_path / "sample.answers.yaml"
    yaml_file.write_text("part_1:\n  - name: sample-00\n    input: |\n      hello\n      world\n    answer: 1\n")

    path, key, name, data = load_yaml_input(f"{yaml_file}:part_1:sample-00")
    assert path == yaml_file
    assert key == "part_1"
    assert name == "sample-00"
    assert data == "hello\nworld"


def test_load_yaml_input_file_tag(tmp_path):
    (tmp_path / "puzzle.txt").write_text("  from file\n")
    yaml_file = tmp_path / "sample.answers.yaml"
    yaml_file.write_text("part_1:\n  - name: puzzle\n    input: !file puzzle.txt\n")

    _, _, _, data = load_yaml_input(f"{yaml_file}:part_1:puzzle")
    assert data == "from file"


def test_load_yaml_input_default_case_name(tmp_path):
    yaml_file = tmp_path / "sample.answers.yaml"
    yaml_file.write_text("part_1:\n  - input: unnamed\n")

    _, _, name, data = load_yaml_input(f"{yaml_file}:part_1:case-00")
    assert name == "case-00"
    assert data == "unnamed"


@pytest.mark.parametrize(
    "spec",
    [
        "missing_colons",
        "only_one:colon",
        "file.yaml::name",
        ":part_1:name",
        "file.yaml:part_1:",
    ],
)
def test_load_yaml_input_invalid_format(spec):
    with pytest.raises(ValueError, match="Invalid --yaml-input format"):
        load_yaml_input(spec)


def test_load_yaml_input_missing_key_and_name(tmp_path):
    yaml_file = tmp_path / "sample.answers.yaml"
    yaml_file.write_text("part_1:\n  - name: sample-00\n    input: foo\n")

    with pytest.raises(ValueError, match="Key 'part_2' not found"):
        load_yaml_input(f"{yaml_file}:part_2:sample-00")

    with pytest.raises(ValueError, match="Test 'missing' not found"):
        load_yaml_input(f"{yaml_file}:part_1:missing")


def test_cli_main_mutually_exclusive_inputs():
    with pytest.raises(SystemExit) as exc_info:
        cli_main(["-i", "data/2026_01.input.txt", "-Y", "data/2026_01.answers.yaml:part_1:sample-00"])
    assert exc_info.value.code == 2
