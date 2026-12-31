def iterative_sum(values):
    total = 0
    for value in values:
        total += value
    return total


def count_zeroes(values):
    def visit(index):
        if index == len(values):
            return 0
        current = 1 if values[index] == 0 else 0
        return current + visit(index + 1)

    return visit(0)


def sum_prefix(values, stop):
    if not 0 <= stop <= len(values):
        raise ValueError("stop out of range")

    def visit(end):
        if end == 0:
            return 0
        return visit(end - 1) + values[end - 1]

    return visit(stop)


if __name__ == "__main__":
    values = [4, 0, -1, 0, 2]
    print(iterative_sum(values))
    print(count_zeroes(values))
    print(sum_prefix(values, 0), sum_prefix(values, 3))
