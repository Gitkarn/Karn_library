from heapq import heappop, heappush
from itertools import count


class WorkQueue:
    def __init__(self):
        self.heap = []
        self.arrival = count()

    def add(self, priority, task):
        heappush(self.heap, (priority, next(self.arrival), task))

    def take(self):
        priority, _, task = heappop(self.heap)
        return priority, task


if __name__ == "__main__":
    queue = WorkQueue()
    queue.add(2, {"name": "A"})
    queue.add(2, {"name": "B"})
    queue.add(1, {"name": "C"})
    while queue.heap:
        priority, task = queue.take()
        print(priority, task["name"])
