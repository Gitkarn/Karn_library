# 함수: 정의와 호출, 인자, 반환값, 이름 범위, 함수를 값처럼 쓰기
def area(width, height=1):
    """직사각형의 넓이를 돌려준다."""
    return width * height


print(area(3, 4), area(3), area(height=5, width=2))  # 위치 인자, 기본값, 키워드 인자
print(area.__doc__)


def show(text):
    print(text.upper() + "!")  # 화면에 보여 줄 뿐 return이 없다


result = show("hi")
print(result)  # return이 없으면 None


def low_high(nums):
    return min(nums), max(nums)  # 쉼표로 묶어 돌려주면 튜플 하나다


lo, hi = low_high([3, 1, 2])  # 05강의 언패킹
print(lo, hi, type(low_high([1])).__name__)


def add_item(items, x):
    items.append(x)  # 호출한 쪽과 같은 리스트를 바꾼다


def rebind(items):
    items = items + ["새것"]  # 매개변수 이름만 새 리스트로 옮겨 갈 뿐 원본은 그대로다


cart = ["사과"]
add_item(cart, "우유")
rebind(cart)
print(cart)

base = 10  # 전역 이름


def add_base(n):
    extra = 1  # 지역 이름: 함수가 끝나면 쓸 수 없다
    return n + base + extra  # 지역에 없는 base는 전역에서 찾는다


print(add_base(5))
try:
    print(extra)
except NameError as e:
    print(type(e).__name__)


def broken():
    base += 1  # 대입이 있으면 base는 이 함수의 지역 이름이다
    return base


try:
    broken()
except UnboundLocalError as e:
    print(type(e).__name__)

words = ["banana", "fig", "cherry", "kiwi"]
print(sorted(words, key=len))  # 함수 len을 괄호 없이 넘긴다. 키가 같으면 원래 순서
print(sorted(words, key=lambda w: w[-1]))  # lambda 매개변수: 식 (이름 없는 함수, 식 하나)
