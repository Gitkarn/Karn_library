from copy import deepcopy

labels = ["draft"]
book = {"left": labels, "right": labels}

shallow = book.copy()
print(shallow is book, shallow["left"] is labels)

edited = book.copy()
edited["left"] = labels.copy()
edited["left"].append("review")
print(edited["left"], book["left"])
assert edited["right"] is labels

snapshot = deepcopy(book)
print(snapshot["left"] is snapshot["right"], snapshot["left"] is labels)
snapshot["right"].append("final")
assert snapshot["left"] == ["draft", "final"]
assert labels == ["draft"]
