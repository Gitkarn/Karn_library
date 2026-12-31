def peek(stack):
    if not stack:
        raise IndexError("empty stack")
    return stack[-1]


def paren_depth(text):
    depth = 0
    maximum = 0
    for char in text:
        if char == "(":
            depth += 1
            maximum = max(maximum, depth)
        elif char == ")":
            depth -= 1
            if depth < 0:
                return None
    return maximum if depth == 0 else None


def first_error(text):
    opening = "([{"
    closing = {")": "(", "]": "[", "}": "{"}
    stack = []
    for index, char in enumerate(text):
        if char in opening:
            stack.append((char, index))
        elif char in closing:
            if not stack or stack[-1][0] != closing[char]:
                return index
            stack.pop()
    return stack[0][1] if stack else None


if __name__ == "__main__":
    print(peek(["A", "B"]))
    print(paren_depth("(()())"))
    print(first_error("a([)]"))
