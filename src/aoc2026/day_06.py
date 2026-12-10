import io
import itertools
import logging
from collections import defaultdict

logger = logging.getLogger(__name__)


def up(location: tuple[int, int]) -> tuple[int, int]:
    return location[0] - 1, location[1]


def down(location: tuple[int, int]) -> tuple[int, int]:
    return location[0] + 1, location[1]


def left(location: tuple[int, int]) -> tuple[int, int]:
    return location[0], location[1] - 1


def right(location: tuple[int, int]) -> tuple[int, int]:
    return location[0], location[1] + 1


layout: dict[tuple[int, int], int] = {}
locations: dict[int, tuple[int, int]] = {}
connections: dict[int, list[int]] = {}


def place_light(light_id: int, location: tuple[int, int]):
    logger.info("placing %r at %r", light_id, location)
    locations[light_id] = location
    layout[location] = light_id


def sort_key(light_id: int):
    # determine how constrained a light is
    # we want to process the most constrained ones first

    # see how many diagonals there are
    # for instance if light_id is E, we're looking for A, C, G, I
    #  A--B--C
    #  |  |  |
    #  D--E--F
    #  |  |  |
    #  G--H--I

    placeable_diags = 0
    neighbors = connections[light_id]
    for a, b in itertools.combinations(sorted(neighbors), 2):
        if locations.get(a) is not None and locations.get(b) is not None:
            common = (set(connections[a]) & set(connections[b])) - {light_id}
            if common:
                placeable_diags += 1

    ret = (-placeable_diags, -len(neighbors), light_id)
    logger.debug("key for %r is %r", light_id, ret)
    return ret


def load_data(input: str):
    layout.clear()
    locations.clear()
    connections.clear()
    for i, line in enumerate(input.splitlines(), start=1):
        light_id_str, connected_ids_str = line.split("-")
        light_id = int(light_id_str)
        connected_lights = [int(x) for x in connected_ids_str.split(",")]
        if light_id not in connections:
            connections[light_id] = []
        assert not any(x in connections[light_id] for x in connected_lights)
        connections[light_id].extend(connected_lights)
        for x in connected_lights:
            if x not in connections:
                connections[x] = []
            assert light_id not in connections[x]
            connections[x].append(light_id)

    # let's make this deterministic for debugging purposes
    for light_id in connections:
        connections[light_id].sort()


def part_1_busted(input: str) -> int:

    load_data(input)

    # let's start drawing it out
    # start with light with the most connections and lowest id
    starting_id = sorted(connections.items(), key=lambda kv_pair: (-len(kv_pair[1]), kv_pair[0]))[0][0]
    logger.info("starting with %r", starting_id)

    # place the starting light at (0, 0)
    place_light(starting_id, (0, 0))

    to_process = {starting_id}
    while to_process:
        # need to pop the most constrained light
        light_id = min(to_process, key=sort_key)
        to_process.remove(light_id)
        # light_id = to_process.pop()
        location = locations[light_id]

        # place its adjacent lights
        to_place = set(x for x in connections[light_id] if x not in locations)
        logger.info("-" * 80)
        logger.info("working on %r at %r; to_place: %r", light_id, location, to_place)

        # look for right angles for example with 6 connecting to {8, 9, 5, 1}
        # see if anything connects to both 8 and 9, or 8 and 5, or 8 and 1
        logger.debug("checking right angle combinations for %r: %r", light_id, sorted(connections[light_id]))
        for a, b in itertools.combinations(sorted(connections[light_id]), 2):
            logger.debug("will check combination: %r, %r", a, b)
        for a, b in itertools.combinations(sorted(connections[light_id]), 2):
            logger.debug("checking combination: %r, %r", a, b)
            common = (set(connections[a]) & set(connections[b])) - {light_id}
            if not common:
                # should we actually do something here though?
                continue
            loc_a, loc_b = locations.get(a), locations.get(b)

            assert len(common) == 1
            common = common.pop()
            common_loc = locations.get(common)

            logger.debug("%r (%r) and %r (%r) are connected through %r (%r)", a, loc_a, b, loc_b, common, common_loc)

            # expect that at least one of them isn't placed
            if loc_a is not None and loc_b is not None:
                logger.debug("both %r and %r are already placed", a, b)
                continue

            if loc_b is not None:
                logger.debug("swapping for code sanity")
                a, b = b, a
                loc_a, loc_b = loc_b, loc_a
                logger.debug("%r and %r are at %r and %r", a, b, loc_a, loc_b)

            # if neither are placed, place one
            if loc_a is None:
                # because of the swap
                assert loc_b is None
                if common_loc is not None:
                    raise NotImplementedError("Need to figure out how to use common_loc")
                # find a spot for a
                for spot in (move(location) for move in [up, right, down, left]):
                    if spot not in layout:
                        place_light(a, spot)
                        to_place.remove(a)
                        to_process.add(a)
                        loc_a = spot
                        break

            assert loc_b is None
            if common_loc is not None:
                # it should be on a diagonal
                if up(right(location)) == common_loc:
                    assert loc_a in (right(location), up(location))
                    if loc_a == up(location):
                        place_light(b, right(location))
                        to_place.remove(b)
                        to_process.add(b)
                        continue
                    else:
                        assert loc_a == right(location)
                        place_light(b, up(location))
                        to_place.remove(b)
                        to_process.add(b)
                        continue
                elif down(right(location)) == common_loc:
                    assert loc_a in (right(location), down(location))
                    if loc_a == down(location):
                        place_light(b, right(location))
                        to_place.remove(b)
                        to_process.add(b)
                        continue
                    else:
                        assert loc_a == right(location)
                        place_light(b, down(location))
                        to_place.remove(b)
                        to_process.add(b)
                        continue
                elif down(left(location)) == common_loc:
                    assert loc_a in (left(location), down(location))
                    if loc_a == down(location):
                        place_light(b, left(location))
                        to_place.remove(b)
                        to_process.add(b)
                        continue
                    else:
                        assert loc_a == left(location)
                        place_light(b, down(location))
                        to_place.remove(b)
                        to_process.add(b)
                        continue
                elif up(left(location)) == common_loc:
                    assert loc_a in (left(location), up(location))
                    if loc_a == up(location):
                        place_light(b, left(location))
                        to_place.remove(b)
                        to_process.add(b)
                        continue
                    else:
                        assert loc_a == left(location)
                        place_light(b, up(location))
                        to_place.remove(b)
                        to_process.add(b)
                        continue
                else:
                    raise NotImplementedError("Not on a diagonal?")
            # find a spot for b adjacent to a
            if loc_a in (up(location), down(location)):
                # check if right or left is free
                for spot in (right(location), left(location)):
                    if spot not in layout:
                        place_light(b, spot)
                        to_place.remove(b)
                        to_process.add(b)
                        break
            elif loc_a in (right(location), left(location)):
                # check if up or down is free
                for spot in (down(location), up(location)):
                    if spot not in layout:
                        place_light(b, spot)
                        to_place.remove(b)
                        to_process.add(b)
                        break
        if to_place:
            raise NotImplementedError("Could not place all items; %r", to_place)

    import pprint

    logger.debug("final layout:\n%s", pprint.pformat(layout))
    min_row = min(r for r, c in layout)
    min_col = min(c for r, c in layout)
    max_row = max(r for r, c in layout)
    max_col = max(c for r, c in layout)
    logger.info("layout bounds: rows %d to %d, cols %d to %d", min_row, max_row, min_col, max_col)
    middle = ((min_row + max_row) // 2, (min_col + max_col) // 2)
    logger.info("middle of layout: %r", middle)
    return layout[middle]


def make_square(a, b, c, d):
    # a and c are diagonally opposite corners of the square
    # b and d are the other two corners
    # return a tuple which uniquely identifies the square regardless of their orientation / reflection

    # A -- B    D -- A    C -- D    B -- C
    # |    |    |    |    |    |    |    |
    # D -- C    C -- B    B -- A    A -- D

    # A->B->C->D
    # A->D->C->B

    # D -- C    A -- D    B -- A    C -- B
    # |    |    |    |    |    |    |    |
    # A -- B    B -- C    C -- D    D -- A

    # (light_id, a, common, b) -> grouped diagnoals sorted inner pairs -> sort the outer pairs

    # We'd store this a ((a, c), (b, d)) with each pair sorted and the outer tuple sorted as well

    return tuple(sorted((tuple(sorted([a, c])), tuple(sorted([b, d])))))


def part_1(input: str) -> int:
    load_data(input)
    logger.debug(f"{len(connections)=}")
    # let's find all the squares / make sure we find each square 4 times
    squares = defaultdict(int)
    squares_by_light = defaultdict(list)
    for light_id, neighbors in connections.items():
        if len(neighbors) < 2:
            logger.debug("skipping light %r; only %d neighbors", light_id, len(neighbors))
        for a, b in itertools.combinations(sorted(neighbors), 2):
            common = (set(connections[a]) & set(connections[b])) - {light_id}
            if not common:
                continue
            assert len(common) == 1
            common = common.pop()
            assert a in connections[light_id]
            assert common in connections[a]
            assert b in connections[common]
            assert light_id in connections[b]
            square = make_square(light_id, a, common, b)
            squares[square] += 1
            squares_by_light[light_id].append(square)
            squares_by_light[a].append(square)
            squares_by_light[common].append(square)
            squares_by_light[b].append(square)
            logger.debug("we have as square %04d->%04d->%04d->%04d", light_id, a, common, b)

    for square, count in squares.items():
        assert count == 4, f"Square {square} should have been found 4 times"

    # keep track which lines need to be checked for expansion
    to_expand_up = []
    to_expand_down = []
    to_expand_left = []
    to_expand_right = []

    # place a square then find adjacent squares
    to_place = set(squares)
    # deterministic
    sq = min(to_place)
    to_place.remove(sq)
    (a, c), (b, d) = sq
    place_light(a, (0, 0))
    place_light(c, (1, 1))
    place_light(b, (0, 1))
    place_light(d, (1, 0))
    to_expand_up.append((a, b))
    to_expand_down.append((d, c))
    to_expand_left.append((a, d))
    to_expand_right.append((b, c))

    print(render())

    while any((to_expand_up, to_expand_down, to_expand_left, to_expand_right)):
        placed = False
        # look for adjacencies
        while to_expand_up:
            placed_a, placed_b = to_expand_up.pop()
            logger.info("expanding up from lights %r, %r", placed_a, placed_b)
            # look for unplaced squares that have placed_a and placed_b
            a_squares = squares_by_light[placed_a]
            b_squares = squares_by_light[placed_b]
            for sq in sorted(a_squares):
                logger.debug("a square: %r", sq)
            for sq in sorted(b_squares):
                logger.debug("b square: %r", sq)

            common = set(a_squares) & set(b_squares) & set(to_place)

            if not common:
                continue

            assert len(common) == 1, f"found {common!r}"
            sq = common.pop()

            logger.debug("adjacent: %r", sq)
            (a, c), (b, d) = sq

            if all(locations.get(x) for x in (a, b, c, d)):
                logger.debug("common: %r already placed somehow?", sq)
                raise ValueError(
                    "Not really an error, just wanted to see if this ever happened; you can remove this exception and continue instead"
                )
                continue

            # A -- B    D -- A    C -- D    B -- C
            # |    |    |    |    |    |    |    |
            # D -- C    C -- B    B -- A    A -- D
            if d == placed_a and c == placed_b:
                place_light(a, up(locations[d]))
                place_light(b, up(locations[c]))
                to_expand_left.append((a, d))
                to_expand_up.append((a, b))
                to_expand_right.append((b, c))
            elif c == placed_a and b == placed_b:
                place_light(d, up(locations[c]))
                place_light(a, up(locations[b]))
                to_expand_left.append((d, c))
                to_expand_up.append((d, a))
                to_expand_right.append((a, b))
            elif b == placed_a and a == placed_b:
                place_light(c, up(locations[b]))
                place_light(d, up(locations[a]))
                to_expand_left.append((c, b))
                to_expand_up.append((c, d))
                to_expand_right.append((d, a))
            elif a == placed_a and d == placed_b:
                place_light(b, up(locations[a]))
                place_light(c, up(locations[d]))
                to_expand_left.append((b, a))
                to_expand_up.append((b, c))
                to_expand_right.append((c, d))
            # D -- C    A -- D    B -- A    C -- B
            # |    |    |    |    |    |    |    |
            # A -- B    B -- C    C -- D    D -- A
            elif a == placed_a and b == placed_b:
                place_light(d, up(locations[a]))
                place_light(c, up(locations[b]))
                to_expand_left.append((d, a))
                to_expand_up.append((d, c))
                to_expand_right.append((c, b))
            elif b == placed_a and c == placed_b:
                place_light(a, up(locations[b]))
                place_light(d, up(locations[c]))
                to_expand_left.append((a, b))
                to_expand_up.append((a, d))
                to_expand_right.append((d, c))
            elif c == placed_a and d == placed_b:
                place_light(b, up(locations[c]))
                place_light(a, up(locations[d]))
                to_expand_left.append((b, c))
                to_expand_up.append((b, a))
                to_expand_right.append((a, d))
            elif d == placed_a and a == placed_b:
                place_light(c, up(locations[d]))
                place_light(b, up(locations[a]))
                to_expand_left.append((c, d))
                to_expand_up.append((c, b))
                to_expand_right.append((b, a))
            else:
                raise AssertionError(
                    "Unexpected square a:%r b:%r c:%r d:%r; placed_a:%r placed_b:%r" % (a, b, c, d, placed_a, placed_b)
                )

            placed = True
            to_place.remove(sq)
            print(render())
            break

        if placed:
            continue

        raise NotImplementedError("while to_expand_down")
        raise NotImplementedError("while to_expand_left")
        raise NotImplementedError("while to_expand_right")


"""
DEBUG:aoc2026.day_06:common: ((1, 156), (1364, 1449))
DEBUG:aoc2026.day_06:common: ((1, 1512), (1327, 1364))



-- 0001 ---- 1364 --
    ||        ||
-- 1449 ---- 0156 --
    ||        ||
"""


def render():
    f = io.StringIO()
    min_row = min(r for r, c in layout)
    min_col = min(c for r, c in layout)
    max_row = max(r for r, c in layout)
    max_col = max(c for r, c in layout)
    middle = ((min_row + max_row) // 2, (min_col + max_col) // 2)
    # print all light ids formatted as a grid
    # max light id lenght is 4
    for r in range(min_row, max_row + 1):
        for c in range(min_col, max_col + 1):
            if (light_id := layout.get((r, c))) is not None:
                f.write(f"-- {light_id:04d} --")
            else:
                f.write(f"--      --")
        f.write("\n")
        for c in range(min_col, max_col + 1):
            f.write(f"    ||    ")
        f.write("\n")
    return f.getvalue()


if __name__ == "__main__":
    logging.basicConfig(level=logging.DEBUG)
    part_1("""\
1-2
2-3
""")
