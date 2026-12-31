from pathlib import Path
from runpy import run_path


def count_leaves(root):
    # TODO: 자식이 둘 다 없는 노드만 센다.
    return 0


def levels(root):
    # TODO: 깊이가 같은 값을 왼쪽부터 한 목록에 담는다.
    return []


def preorder_with_stack(root):
    # TODO: 스택으로 전위 순서를 만든다.
    return []


if __name__ == "__main__":
    demo = run_path(str(Path(__file__).with_name("demo.py")))
    tree = demo["sample_tree"]()
    print(count_leaves(tree))
    print(levels(tree))
    print(preorder_with_stack(tree))
