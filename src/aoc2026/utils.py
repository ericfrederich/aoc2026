from pathlib import Path

from ruamel.yaml import YAML


def load_answers_yaml(yaml_path: Path):
    yaml = YAML(typ="safe")

    def file_constructor(loader, node):
        rel_path = loader.construct_scalar(node)
        return (yaml_path.parent / rel_path).read_text()

    yaml.constructor.add_constructor("!file", file_constructor)
    return yaml.load(yaml_path)
