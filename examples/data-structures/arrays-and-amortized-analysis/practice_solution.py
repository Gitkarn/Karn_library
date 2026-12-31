def read_slot(slots, size, index):
    if not 0 <= index < size:
        raise IndexError(index)
    return slots[index]


def insert_slot(slots, size, index, value):
    if not 0 <= index <= size:
        raise IndexError(index)
    if size == len(slots):
        raise OverflowError("no free slot")
    for position in range(size, index, -1):
        slots[position] = slots[position - 1]
    slots[index] = value
    return size + 1


def copied_after(appends):
    capacity = 1
    copied = 0
    for size in range(appends):
        if size == capacity:
            copied += capacity
            capacity *= 2
    return copied


if __name__ == "__main__":
    buffer = [7, 9, None, None]
    print(read_slot(buffer, 2, 1))
    size = insert_slot(buffer, 2, 1, 8)
    print(buffer[:size])
    print(copied_after(5))
