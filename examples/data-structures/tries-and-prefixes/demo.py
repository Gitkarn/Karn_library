class Node:
    def __init__(self):
        self.children = {}
        self.is_word = False


class Trie:
    def __init__(self):
        self.root = Node()

    def insert(self, word):
        node = self.root
        for char in word:
            if char not in node.children:
                node.children[char] = Node()
            node = node.children[char]
        node.is_word = True

    def find_node(self, text):
        node = self.root
        for char in text:
            node = node.children.get(char)
            if node is None:
                return None
        return node

    def contains(self, word):
        node = self.find_node(word)
        return node is not None and node.is_word

    def has_prefix(self, prefix):
        return self.find_node(prefix) is not None


if __name__ == "__main__":
    trie = Trie()
    for word in ("car", "cart", "cat"):
        trie.insert(word)
    for text in ("ca", "car", "cart", "cab"):
        print(text, trie.has_prefix(text), trie.contains(text))
