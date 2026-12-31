from pathlib import Path
from runpy import run_path


def count_matches(trie, prefix):
    node = trie.find_node(prefix)
    if node is None:
        return 0
    count = 0
    stack = [node]
    while stack:
        node = stack.pop()
        count += int(node.is_word)
        stack.extend(node.children.values())
    return count


def completions(trie, prefix):
    node = trie.find_node(prefix)
    if node is None:
        return []
    result = []
    suffix = []

    def visit(current):
        if current.is_word:
            result.append(prefix + "".join(suffix))
        for char in sorted(current.children):
            suffix.append(char)
            visit(current.children[char])
            suffix.pop()

    visit(node)
    return result


def longest_word_prefix(trie, text):
    node = trie.root
    best = 0 if node.is_word else None
    for end, char in enumerate(text, start=1):
        node = node.children.get(char)
        if node is None:
            break
        if node.is_word:
            best = end
    return None if best is None else text[:best]


if __name__ == "__main__":
    demo = run_path(str(Path(__file__).with_name("demo.py")))
    trie = demo["Trie"]()
    for word in ("car", "cart", "cat"):
        trie.insert(word)
    print(count_matches(trie, "ca"))
    print(completions(trie, "ca"))
    print(longest_word_prefix(trie, "carton"))
