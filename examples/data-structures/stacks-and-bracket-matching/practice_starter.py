def peek(stack):
    # TODO: 빈 스택에서 IndexError를 내고 꼭대기를 읽는다.
    return None


def paren_depth(text):
    # TODO: 소괄호가 올바르면 최대 깊이, 아니면 None을 반환한다.
    return None


def first_error(text):
    # TODO: 잘못된 닫는 위치나 가장 먼저 열린 미해결 위치를 반환한다.
    return None


if __name__ == "__main__":
    print(peek(["A", "B"]))
    print(paren_depth("(()())"))
    print(first_error("a([)]"))
