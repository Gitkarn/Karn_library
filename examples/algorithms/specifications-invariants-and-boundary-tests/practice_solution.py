def count_positive_prefix(values, stop):
    if not 0 <= stop <= len(values):
        raise ValueError("stop out of range")
    count = 0
    for index in range(stop):
        if values[index] > 0:
            count += 1
    return count


def first_nonpositive(values):
    for index, value in enumerate(values):
        if value <= 0:
            return index
    return None


def positive_prefix_length(values):
    boundary = first_nonpositive(values)
    return len(values) if boundary is None else boundary


if __name__ == "__main__":
    values = [3, 0, -2, 5]
    print(count_positive_prefix(values, 3))
    print(first_nonpositive([0, 3]), first_nonpositive([3]))
    print(positive_prefix_length(values), positive_prefix_length([3, 5]))
