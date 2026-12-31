class Node:
    def __init__(self, value, next_node=None):
        self.value = value
        self.next = next_node


def push_front(head, value):
    # TODO: 새 첫 노드를 만들고 그 노드를 반환한다.
    return None


def pop_front(head):
    # TODO: 첫 값을 반환하고 새 head를 함께 돌려준다.
    return head, None


def remove_first(head, target):
    # TODO: 처음 일치한 노드만 건너뛰도록 연결한다.
    return None


if __name__ == "__main__":
    head = push_front(Node("B"), "A")
    print(head.value if head is not None else None)
    head, value = pop_front(Node("A", Node("B")))
    print(value, head.value if head is not None else None)
    head = remove_first(Node("B", Node("C")), "C")
    print(head.value if head is not None else None)
