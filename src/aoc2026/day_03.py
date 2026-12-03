import logging

logger = logging.getLogger(__name__)


def part_1(input: str):
    data = input.splitlines()
    for row in data:
        assert len(row) == len(data)
        assert not (set(row) - {".", "#"})
    puzzle_size = len(data)
    # we'll notate the 4 corners like this:
    # A...B
    # .....
    # .....
    # .....
    # C...D

    count = 0
    for row_idx, row in enumerate(data[:-1]):
        for a_idx, a in enumerate(row[:-1]):
            if not a == "#":
                continue
            # we have A
            max_size = min(
                # can't go past the bottom
                (puzzle_size - row_idx - 1),
                # can't go too far right
                (puzzle_size - a_idx - 1),
            )
            for b_idx, b in enumerate(row[a_idx + 1 : a_idx + max_size + 1], start=a_idx + 1):
                if not b == "#":
                    continue
                # we have A and B
                size = b_idx - a_idx
                if not data[row_idx + size][a_idx] == "#":
                    continue
                # we have A, B, and C
                if not data[row_idx + size][a_idx + size] == "#":
                    continue
                # we have A, B, C, and D
                count += 1
    return count


def part_2(input: str):
    print("********** INPUT **********")
    print(input)
    print("*" * 80)
    data = input.splitlines()
    for row in data:
        assert len(row) == len(data)
        assert not (set(row) - {".", "#"})
    puzzle_size = len(data)
    print(f"{puzzle_size=}")
    # we'll notate the 4 corners like this:

    # Size 3; offset 1
    #   .A...
    #   ....B
    #   .....
    #   C....
    #   ...D.

    # Size 1; offset -1
    #  .....
    #  ..B..
    #  .AD..
    #  .C...
    #  .....

    # Size 1; offset 1
    #  .....
    #  .A...
    #  .CB..
    #  ..D..
    #  .....

    # Size 3; offset -2
    #   ........
    #   ....B...
    #   ........
    #   .A......
    #   ......C.
    #   ........
    #   ...D....
    #   ........

    # Invalid: don't let negative offset go equal or beyond size
    # When equal it makes a diamond and can be created the same with positive
    # Size 3; offset -3       Size 3; offset 3
    #   ....B.....            ....A.....
    #   ..........            ..........
    #   ..........            ..........
    #   .A.....C..            .D.....B..
    #   ..........            ..........
    #   ..........            ..........
    #   ....D.....            ....C.....
    #   ..........            ..........

    count = 0
    # don't need to go to the last row because any A square there would be out of bounds
    for row_idx, row in enumerate(data[:-1]):
        # similarly we don't need to go to the last column either
        for a_idx, a in enumerate(row[:-1]):
            # Look for A
            if not a == "#":
                continue

            # if this square is not offset at all
            max_size_aligned = min(
                # can't go past the bottom
                (puzzle_size - row_idx - 1),
                # can't go too far right
                (puzzle_size - a_idx - 1),
            )

            # The max negative offset is easy, it's the row_idx
            # If we subtract more, we're negative
            max_neg_offset = min(row_idx, max_size_aligned)
            # the max positive offset is also easy, it's the a_idx
            # for each positive offset, it'd push D to the left
            # and you can't go more left than you're already right
            max_pos_offset = min(a_idx, max_size_aligned)

            print(f"Found A at {row_idx=}, {a_idx=}; {max_neg_offset=}, {max_pos_offset=}, {max_size_aligned=}")

            for offset in range(-max_neg_offset, max_pos_offset + 1):
                # offset cannot be bigger than the size
                # offset <= size
                # size >= offset

                min_size = abs(offset) or 1

                if offset == 0:
                    # square, just need to check bottom and right
                    max_size = min(
                        (puzzle_size - row_idx - 1),  # can't go past the bottom
                        (puzzle_size - a_idx - 1),  # can't go too far right
                    )
                elif offset < 0:
                    # negative offset, need to check top and right differently
                    max_size = min(
                        (puzzle_size - row_idx - 1),  # can't go past the bottom
                        (puzzle_size - a_idx - 1 + offset),  # can't go too far right
                    )
                elif offset > 0:
                    # positive offset, need to check bottom and left
                    max_size = min(
                        (puzzle_size - row_idx - 1 - offset),  # can't go past the bottom
                        (puzzle_size - a_idx - 1),  # can't go too far right
                    )
                else:
                    raise ValueError(f"Unexpected offset value: {offset}")

                for size in range(min_size, max_size + 1):
                    if offset < 0 and abs(offset) == size:
                        continue

                    # Look for B
                    if not data[row_idx + offset][a_idx + size] == "#":
                        continue

                    # Look for C
                    if not data[row_idx + size + offset][a_idx + size - offset] == "#":
                        continue

                    # Look for D
                    if not data[row_idx + size][a_idx - offset] == "#":
                        continue

                    count += 1

    return count
