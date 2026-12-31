class DoublingArray:
    def __init__(self):
        self.slots = [None]
        self.size = 0

    def append(self, value):
        copied = 0
        if self.size == len(self.slots):
            larger = [None] * (2 * self.size)
            for index in range(self.size):
                larger[index] = self.slots[index]
                copied += 1
            self.slots = larger
        self.slots[self.size] = value
        self.size += 1
        return copied


if __name__ == "__main__":
    array = DoublingArray()
    print(array.size, len(array.slots), 0)
    for item in range(1, 6):
        copied = array.append(item)
        print(array.size, len(array.slots), copied)
