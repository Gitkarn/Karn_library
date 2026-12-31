def balanced(text):
    opening = "([{"
    closing = {")": "(", "]": "[", "}": "{"}
    stack = []
    for char in text:
        if char in opening:
            stack.append(char)
        elif char in closing:
            if not stack or stack[-1] != closing[char]:
                return False
            stack.pop()
    return not stack


if __name__ == "__main__":
    for text in ("", "a([{}])", "([)]", ")", "((", "x"):
        print(repr(text), balanced(text))
