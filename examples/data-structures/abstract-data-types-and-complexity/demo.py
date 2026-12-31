def scan(values, target):
    comparisons = 0
    for value in values:
        comparisons += 1
        if value == target:
            return True, comparisons
    return False, comparisons


if __name__ == "__main__":
    values = [7, 2, 7, 5]
    for target in (7, 5, 9):
        found, comparisons = scan(values, target)
        print(target, found, comparisons)
    print("빈 입력:", scan([], 7))
