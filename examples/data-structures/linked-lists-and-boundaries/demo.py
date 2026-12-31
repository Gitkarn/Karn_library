class Node:
    def __init__(self, value, next_node=None):
        self.value = value
        self.next = next_node


def as_list(head):
    values = []
    current = head
    while current is not None:
        values.append(current.value)
        current = current.next
    return values


if __name__ == "__main__":
    head = Node("A", Node("C"))
    print(as_list(head))
    head.next = Node("B", head.next)
    print(as_list(head))
    head.next = head.next.next
    print(as_list(head))
    print(as_list(None))
