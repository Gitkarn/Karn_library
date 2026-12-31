def unique_labels(labels):
    seen = set()
    result = []
    for label in labels:
        key = label.strip().casefold()
        if key not in seen:
            seen.add(key)
            result.append(label)
    return result


def lookup(items, label):
    key = label.strip().casefold()
    return key in items, items.get(key)


def sorted_rows(items):
    def order(row):
        key, value = row
        return value, key

    return sorted(items.items(), key=order)


if __name__ == "__main__":
    print(unique_labels([" PlUm ", "pear", "PLUM"]))
    print(lookup({"plum": None}, " PLUM "), lookup({"plum": None}, "pear"))
    print(sorted_rows({"pear": 2, "plum": 1, "apple": 2}))
