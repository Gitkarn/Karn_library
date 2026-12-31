def make_adjacency_lists(vertex_count, edges):
    if vertex_count < 0:
        raise ValueError("negative vertex count")
    adjacent = [[] for _ in range(vertex_count)]
    for source, target in edges:
        if not (0 <= source < vertex_count and 0 <= target < vertex_count):
            raise ValueError("vertex out of range")
        if source == target:
            raise ValueError("self loop")
        adjacent[source].append(target)
        adjacent[target].append(source)

    for neighbors in adjacent:
        if len(neighbors) != len(set(neighbors)):
            raise ValueError("duplicate edge")
    return adjacent


def to_matrix(adjacent):
    size = len(adjacent)
    matrix = [[False] * size for _ in range(size)]
    for source, neighbors in enumerate(adjacent):
        for target in neighbors:
            matrix[source][target] = True
    return matrix


if __name__ == "__main__":
    adjacent = make_adjacency_lists(4, [(0, 1), (0, 2), (1, 2)])
    matrix = to_matrix(adjacent)
    print(adjacent)
    for row in matrix:
        print(" ".join("1" if cell else "0" for cell in row))
    print(2 in adjacent[0], matrix[0][2], matrix[1][3])
