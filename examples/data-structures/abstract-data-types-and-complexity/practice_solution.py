def first_index(values, target):
    for index, value in enumerate(values):
        if value == target:
            return index
    return None


def count_matches(values, target):
    count = 0
    for value in values:
        if value == target:
            count += 1
    return count


def pair_count(size):
    count = 0
    for i in range(size):
        for j in range(i + 1, size):
            count += 1
    return count


if __name__ == "__main__":
    print(first_index([4, 4, 9], 4))
    print(count_matches([4, 4, 9], 4))
    print(pair_count(5))
