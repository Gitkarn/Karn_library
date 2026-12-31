from pathlib import Path
from runpy import run_path


def count_matches(trie, prefix):
    # TODO: prefix 아래에서 단어 끝 표시를 센다.
    return 0


def completions(trie, prefix):
    # TODO: prefix로 시작하는 저장된 단어를 사전식으로 반환한다.
    return []


def longest_word_prefix(trie, text):
    # TODO: text의 접두사 중 저장된 가장 긴 단어를 반환한다.
    return None


if __name__ == "__main__":
    demo = run_path(str(Path(__file__).with_name("demo.py")))
    trie = demo["Trie"]()
    for word in ("car", "cart", "cat"):
        trie.insert(word)
    print(count_matches(trie, "ca"))
    print(completions(trie, "ca"))
    print(longest_word_prefix(trie, "carton"))
