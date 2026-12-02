pattern = "roygbv"

# build a distance look up from each letter to every other letter
distances = {}
for start_chr in pattern:
    start_pos = pattern.index(start_chr)
    for end_char in pattern:
        end_pos = pattern.index(end_char)
        distance = end_pos - start_pos
        if distance <= 0:
            distance += len(pattern)
        distances[(start_chr, end_char)] = distance


def part_1(input_data: str):
    position = pattern[0]
    distance = 0
    for waypoint in input_data:
        distance += distances[(position, waypoint)]
        position = waypoint
    return distance


def part_2(input_data: str):
    long_order = pattern[0] + pattern[1:][::-1]
    sorted_input = sorted(input_data, key=lambda c: long_order.index(c))
    return part_1(sorted_input)
