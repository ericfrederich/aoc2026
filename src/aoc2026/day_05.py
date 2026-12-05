import itertools
import logging
import re

logger = logging.getLogger(__name__)


def build_operations(buttons: list[str]) -> dict[str, callable]:
    # build and operations lookup of callables for each button
    operations = {}
    for button in buttons:
        if button.isdigit():
            operations[button] = lambda d, n=int(button): d * 10 + n
        elif button.startswith("*"):
            assert button[1:].isdigit()
            operations[button] = lambda d, n=int(button[1:]): d * n
        elif button.startswith("/"):
            assert button[1:].isdigit()
            operations[button] = lambda d, n=int(button[1:]): d // n
        elif "->" in button:
            search, replace = re.fullmatch(r"(\d*)->(\d*)", button).groups()
            operations[button] = lambda d, search=search, replace=replace: int(str(d).replace(search, replace))
        elif button == "oct":
            operations[button] = lambda d: int(oct(d)[2:])
        elif button == "bksp":
            operations[button] = lambda d: d // 10
        else:
            raise NotImplementedError(f"{button=}")
    return operations


def part_1(input: str):
    buttons = re.findall(r"\[([^]]*)\]", input)
    logger.debug("buttons: %r", buttons)
    operations = build_operations(buttons)

    values = set()
    for sequence_length in range(4):
        logger.info("*" * 80)
        logger.info("* sequence_length: %r", sequence_length)
        logger.info("*" * 80)
        for x in itertools.product(buttons, repeat=sequence_length):
            display = 0
            logger.debug("display: %8d; processing %r", display, x)
            for button in x:
                display = operations[button](display)
            logger.debug("got    : %8d", display)
            values.add(display)
    return sum(values)


def part_2(input: str):
    buttons = re.findall(r"\[([^]]*)\]", input)
    logger.debug("buttons: %r", buttons)
    operations = build_operations(buttons)

    # unlimited button presses
    # if an operation makes the display overflow it is a no-op

    values = {0}
    processed = set()

    while todo := sorted(values - processed):
        logger.debug("todo: %r", todo)
        for value in todo:
            logger.debug("processing %r", value)
            for button in buttons:
                new_value = operations[button](value)
                if new_value >= 10000:
                    continue
                values.add(new_value)
            processed.add(value)
    return sum(values)
