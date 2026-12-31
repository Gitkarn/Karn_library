def bucket_counts(keys, capacity):
    counts = [0] * capacity
    for key in set(keys):
        counts[key % capacity] += 1
    return counts


def growth_moves(count):
    capacity = 4
    moved = 0
    for size in range(1, count + 1):
        if 4 * size > 3 * capacity:
            moved += size
            capacity *= 2
    return moved


def probe_find(slots, key, deleted):
    capacity = len(slots)
    for step in range(capacity):
        index = (key + step) % capacity
        entry = slots[index]
        if entry is None:
            break
        if entry is not deleted and entry == key:
            return index
    return None


if __name__ == "__main__":
    print(bucket_counts([1, 5, 2, 5], 4))
    print(growth_moves(7))
    marker = object()
    print(probe_find([7, None, None, marker], 7, marker))
