def insertion_sort(items, key):
    """같은 키의 순서를 보존하며 리스트를 제자리에서 정렬한다."""
    for index in range(1, len(items)):
        current = items[index]
        current_key = key(current)
        hole = index
        while hole > 0 and current_key < key(items[hole - 1]):
            items[hole] = items[hole - 1]
            hole -= 1
        items[hole] = current


if __name__ == "__main__":
    records = [(3, "A"), (1, "B"), (3, "C"), (2, "D")]
    print("정렬 전", records)
    insertion_sort(records, key=lambda record: record[0])
    print("정렬 후", records)
