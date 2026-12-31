class Node:
    def __init__(self, value, next_node=None):
        self.value = value
        self.next = next_node


def push_front(head, value):
    return Node(value, head)


def pop_front(head):
    if head is None:
        raise IndexError("empty list")
    return head.next, head.value


def remove_first(head, target):
    previous = None
    current = head
    while current is not None:
        if current.value == target:
            if previous is None:
                return current.next
            previous.next = current.next
            break
        previous = current
        current = current.next
    return head


if __name__ == "__main__":
    head = push_front(None, "C")
    head = push_front(head, "B")
    head = push_front(head, "A")
    head, value = pop_front(head)
    print(value, head.value)
    head = remove_first(head, "C")
    print(head.value, head.next)
