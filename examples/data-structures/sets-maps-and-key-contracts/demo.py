def item_key(label):
    return label.strip().casefold()


def catalog(records):
    items = {}
    changed = set()
    for label, value in records:
        key = item_key(label)
        if key in items and items[key] != value:
            changed.add(key)
        items[key] = value
    return items, changed


if __name__ == "__main__":
    items, changed = catalog([(" Pear ", "ripe"), ("PLUM", None), ("pear", "green")])
    print(list(items.items()))
    print(sorted(changed))
    print("plum" in items, "apple" in items)
    print(sorted(items))
