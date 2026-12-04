import logging

logger = logging.getLogger(__name__)


def do_part_1(barcode: str):
    # strip the left-most ?'s
    puzzle = barcode.lstrip("?")
    leading_wildcards = len(barcode) - len(puzzle)
    logger.debug("barcode %r has %d leading ?'s", barcode, leading_wildcards)
    logger.debug("puzzle: %r", puzzle)
    if not puzzle:
        return 1
    for size in range(1, len(puzzle) + 1):
        pattern = [c if c != "?" else ["r", "o", "y", "g", "b", "v"] for c in puzzle[0:size]]
        logger.debug("trying with size %r; pattern %r", size, pattern)
        if size == len(puzzle):
            logger.debug("no need to try here; it's as big as can be")
            return size
        for i in range(size, len(puzzle), size):
            chunk = puzzle[i : i + size]
            logger.debug("checking i:%r; chunk:%r", i, chunk)
            match = True
            for p, c in zip(pattern, chunk):
                logger.debug("  comparing p:%r, c:%r", p, c)
                if c == "?":
                    logger.debug("    match on ?")
                    continue
                if any(x == c for x in p):
                    logger.debug("    match")
                    # if we matched because of a wildcard, lock that wildcard in for the rest of the chunks
                    if isinstance(p, list):
                        p[:] = [c]
                    continue
                if p != c:
                    logger.debug("    nope")
                    match = False
                    break
            if match:
                logger.debug("pattern %r works for chunk %r", pattern, chunk)
                continue
            else:
                break
        else:
            # we never broke; so it's the answer
            logger.debug("we never broke for size %r", size)
            return size

    # add the leading ?'s back
    logger.debug("we never broke at all??")
    raise AssertionError("should have broke")


def part_1(input: str):
    barcodes = input.splitlines()
    total = 0
    for barcode in barcodes:
        total += do_part_1(barcode)
    return total


def part_2(input: str):
    barcode = "".join(input.splitlines())
    return do_part_1(barcode)
