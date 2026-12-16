# 확인 퀴즈의 정답을 실행으로 검증한다. 여기에 적은 assert만 검증되며, 본문 정답과의 일치는 작성자가 맞춘다.
d = {"a": 1, "b": 2}
assert [x for x in d] == ["a", "b"]                     # Q1: 6강 복습, for x in d는 키만 돈다


def no_return():
    x = 1


def bare_return():
    return


def early(n):
    for i in range(n):
        if i == 2:
            return i  # return을 만나면 반복도 함수도 바로 끝난다
    return -1


assert no_return() is None and bare_return() is None   # Q2: return이 없거나 값 없는 return이면 None
assert early(5) == 2 and early(2) == -1
assert print(end="") is None                            # print도 None을 돌려준다


def append_one(a):
    a.append(1)


def rebind_one(a):
    a = a + [1]
    return a


def iadd_one(a):
    a += [1]  # 리스트의 +=는 제자리 변경이다


def inc(n):
    n += 1
    return n


lst = []
append_one(lst)
assert lst == [1]                                       # Q3: 같은 객체를 가리키므로 변경이 보인다
assert rebind_one(lst) == [1, 1] and lst == [1]         # 이름만 옮겨 가면 원본은 그대로
iadd_one(lst)
assert lst == [1, 1]                                    # +=는 가변 리스트를 제자리에서 바꾼다
n = 5
assert inc(n) == 6 and n == 5                           # 정수는 불변이라 호출한 쪽은 그대로
t = (1, 2)


def tup_inc(t):
    t += (3,)
    return t


assert tup_inc(t) == (1, 2, 3) and t == (1, 2)          # 튜플의 +=는 새 튜플이다


def same_object(a):
    return a


assert same_object(lst) is lst                          # 이론 2: 인자와 매개변수는 같은 객체

g = 1


def set_local():
    g = 2
    return g


assert set_local() == 2 and g == 1                      # Q4: 함수 안의 대입은 지역 이름
glist = []


def mutate_global():
    glist.append(1)  # 대입이 아니라 변경이므로 전역 리스트를 바꾼다


mutate_global()
assert glist == [1]


def iadd_global():
    glist += [2]


try:
    iadd_global()
    raise SystemExit("대입이 있으면 지역 이름이라 UnboundLocalError여야 한다")
except UnboundLocalError as e:
    assert isinstance(e, NameError)                     # UnboundLocalError는 NameError의 하위 종류


def with_global():
    global g
    g = 3


with_global()
assert g == 3                                           # global 선언이 있으면 전역 이름에 대입


def param_local(p):
    return p


param_local(1)
try:
    p
    raise SystemExit("매개변수는 함수 밖에서 쓸 수 없어야 한다")
except NameError:
    pass
try:
    exec("max = 3\nmax([1, 2])", {})
    raise SystemExit("max를 숫자로 가리면 호출이 TypeError여야 한다")
except TypeError:
    pass                                                # 이론 3: 내장 이름도 대입하면 가려진다
try:
    later()
    raise SystemExit("def 전에 부르면 NameError여야 한다")
except NameError:
    pass


def later():
    return 1


def f(a, b=2):
    return (a, b)


assert f(1) == (1, 2) and f(1, 3) == (1, 3) and f(b=5, a=0) == (0, 5) and f(1, b=4) == (1, 4)  # 이론 2
for bad_call in ("f()", "f(1, 2, 3)", "f(1, c=3)", "f(1, a=2)"):
    try:
        exec(bad_call, {"f": f})
        raise SystemExit("인자가 맞지 않으면 TypeError여야 한다")
    except TypeError:
        pass
for bad_src in ("f(a=1, 2)", "def h(a=1, b): pass", "lambda x: return x"):
    try:
        compile(bad_src, "<quiz>", "exec")
        raise SystemExit("문법 오류여야 한다")
    except SyntaxError:
        pass                                            # 위치 인자는 키워드 인자 앞, 기본값은 뒤쪽, lambda는 식 하나


def collect(x, items=[]):
    items.append(x)
    return items


assert collect(1) is collect(2) and collect(3) == [1, 2, 3]  # 가변 기본값은 호출마다 새로 만들어지지 않는다


def collect_safe(x, items=None):
    if items is None:
        items = []
    items.append(x)
    return items


assert collect_safe(1) == [1] and collect_safe(2) == [2]


def pair():
    return 1, 2


assert pair() == (1, 2) and type(pair()) is tuple       # 쉼표로 돌려주면 튜플

words = ["banana", "fig", "cherry", "kiwi"]
assert sorted(words, key=len) == ["fig", "kiwi", "banana", "cherry"]  # Q5: 같은 키는 원래 순서
assert sorted(words, key=lambda w: w[-1]) == ["banana", "fig", "kiwi", "cherry"]
assert words == ["banana", "fig", "cherry", "kiwi"]
try:
    sorted(words, key=len())
    raise SystemExit("len()은 인자가 없어 TypeError여야 한다")
except TypeError:
    pass                                                # key에는 함수를 괄호 없이 넘긴다
calls = []
sorted(["b", "a", "c"], key=lambda w: calls.append(w) or w)
assert calls == ["b", "a", "c"]                         # key 함수는 항목마다 한 번 부른다
assert max(["bb", "a", "ccc"], key=len) == "ccc" and min([("x", 3), ("y", 1)], key=lambda p: p[1]) == ("y", 1)


def double(x):
    return x * 2


double2 = lambda x: x * 2
assert double(4) == double2(4) == 8 and double2.__name__ == "<lambda>"
h = double
assert h is double and h(3) == 6 and type(double).__name__ == "function"
assert double.__name__ == "double" and double.__doc__ is None


def documented():
    """설명 한 줄."""


assert documented.__doc__ == "설명 한 줄." and documented() is None
print("quiz ok")
