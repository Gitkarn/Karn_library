class RingQueue:
    def __init__(self, capacity):
        if capacity <= 0:
            raise ValueError("capacity must be positive")
        self.slots = [None] * capacity
        self.head = 0
        self.size = 0

    def push(self, value):
        capacity = len(self.slots)
        if self.size == capacity:
            raise OverflowError("full queue")
        tail = (self.head + self.size) % capacity
        self.slots[tail] = value
        self.size += 1

    def pop(self):
        if self.size == 0:
            raise IndexError("empty queue")
        value = self.slots[self.head]
        self.slots[self.head] = None
        self.head = (self.head + 1) % len(self.slots)
        self.size -= 1
        return value


if __name__ == "__main__":
    queue = RingQueue(3)
    for value in ("A", "B", "C"):
        queue.push(value)
    print(queue.pop())
    queue.push("D")
    print(queue.slots, queue.head, queue.size)
    print([queue.pop(), queue.pop(), queue.pop()])
