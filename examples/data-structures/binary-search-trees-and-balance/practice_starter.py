from pathlib import Path
from runpy import run_path


def sorted_keys(root):
    # TODO: 중위 순회로 키를 오름차순으로 모은다.
    return []


def keys_in_range(root, low, high):
    # TODO: low 이상 high 미만의 키만 모으고 불필요한 가지를 건너뛴다.
    return []


def build_balanced(keys, make_node):
    # TODO: 정렬된 키의 가운데마다 make_node(key)로 노드를 만든다.
    return None


if __name__ == "__main__":
    demo = run_path(str(Path(__file__).with_name("demo.py")))
    tree = build_balanced([1, 2, 3, 4, 5, 6, 7], demo["Node"])
    print(sorted_keys(tree))
    print(keys_in_range(tree, 3, 6))
    print(demo["height"](tree))
