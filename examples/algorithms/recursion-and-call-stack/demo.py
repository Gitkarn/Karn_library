def recursive_sum(values):
    def visit(index):
        if index == len(values):
            return 0
        return values[index] + visit(index + 1)

    return visit(0)


if __name__ == "__main__":
    for values in ([4, -1, 2], [], [-4], [2, 2]):
        print(values, "->", recursive_sum(values))
