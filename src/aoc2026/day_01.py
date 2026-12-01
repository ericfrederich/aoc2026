from collections import Counter
from functools import reduce
from operator import mul


def part_1(input_data: str):
    return reduce(
        mul, [item_id for item_id, _ in Counter([int(line) for line in input_data.splitlines()]).most_common(3)]
    )


def part_2(input_data: str):
    return reduce(
        mul,
        [item_id for item_id, _ in Counter([int(line) for line in input_data.splitlines()]).most_common()[-3:]],
    )
