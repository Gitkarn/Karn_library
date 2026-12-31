from collections import deque


def ring_values(slots, head, size):
    return [slots[(head + offset) % len(slots)] for offset in range(size)]


def keep_latest(values, capacity):
    return list(deque(values, maxlen=capacity))


def take_turns(names, count):
    waiting = deque(names)
    result = []
    for _ in range(count):
        if not waiting:
            break
        name = waiting.popleft()
        result.append(name)
        waiting.append(name)
    return result


if __name__ == "__main__":
    print(ring_values(["D", "B", "C"], 1, 3))
    print(keep_latest("ABCD", 2))
    print(take_turns(["A", "B", "C"], 5))
