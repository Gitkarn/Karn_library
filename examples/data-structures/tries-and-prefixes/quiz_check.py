from pathlib import Path
from runpy import run_path


folder = Path(__file__).parent
Trie = run_path(str(folder / "demo.py"))["Trie"]
practice = run_path(str(folder / "practice_solution.py"))
count_matches = practice["count_matches"]
completions = practice["completions"]
longest_word_prefix = practice["longest_word_prefix"]

trie = Trie()
assert trie.has_prefix("") and not trie.contains("")
assert not trie.has_prefix("c") and completions(trie, "") == []
assert count_matches(trie, "") == 0 and longest_word_prefix(trie, "") is None
for word in ("cart", "cat", "car", "car", "나무", "나"):
    trie.insert(word)
assert trie.has_prefix("ca") and not trie.contains("ca")
assert trie.contains("car") and trie.contains("cart") and not trie.contains("CAR")
assert trie.contains("나") and trie.contains("나무")
assert count_matches(trie, "car") == 2 and completions(trie, "car") == ["car", "cart"]
assert completions(trie, "나") == ["나", "나무"]
assert count_matches(trie, "cab") == 0 and completions(trie, "cab") == []
assert longest_word_prefix(trie, "carton") == "cart"
assert longest_word_prefix(trie, "cab") is None

trie.insert("")
assert trie.contains("") and count_matches(trie, "") == 6
assert completions(trie, "") == ["", "car", "cart", "cat", "나", "나무"]
assert longest_word_prefix(trie, "cab") == "" and longest_word_prefix(trie, "") == ""
print("경계 검사 통과")
