# 확인 퀴즈의 정답을 실행으로 검증한다. 여기에 적은 assert만 검증되며, 본문 정답과의 일치는 작성자가 맞춘다.
import math
import random
import tempfile
import warnings
from pathlib import Path


def add(a, b=1):
    return a + b


assert add(2) == 3                                      # Q1: 7강 복습, 기본값

assert type(math) is type(random) and math.__name__ == "math"  # 이론 1: import는 모듈 객체를 이름에 붙인다
assert math.sqrt(16) == 4.0 and type(math.sqrt(16)) is float
assert math.floor(2.7) == 2 and math.ceil(2.1) == 3 and type(math.floor(2.7)) is int
assert math.floor(-2.5) == -3 and math.ceil(-2.5) == -2
assert math.isclose(0.1 + 0.2, 0.3) and 0.1 + 0.2 != 0.3
ns = {}
exec("from math import sqrt\nr = sqrt(9)", ns)
assert ns["r"] == 3.0 and "sqrt" in ns and "math" not in ns  # from ... import는 그 이름만 붙인다
try:
    exec("import no_such_module_xyz", {})
    raise SystemExit("없는 모듈은 ModuleNotFoundError여야 한다")
except ModuleNotFoundError as e:
    assert isinstance(e, ImportError)
random.seed(7)
a = [random.randint(1, 6) for _ in range(1000)]
random.seed(7)
b = [random.randint(1, 6) for _ in range(1000)]
assert a == b and min(a) == 1 and max(a) == 6           # 같은 시드는 같은 열, randint는 양 끝 포함
random.seed(7)
x = random.random()
random.seed(7)
assert x == random.random() and 0 <= x < 1
assert random.choice(["a", "b", "c"]) in ("a", "b", "c")


def trace(fail):
    log = []
    try:
        log.append("try")
        if fail:
            1 / 0
    except ZeroDivisionError:
        log.append("except")
    else:
        log.append("else")
    finally:
        log.append("finally")
    return log


assert trace(False) == ["try", "else", "finally"]       # Q2: 예외가 없으면 else, 항상 finally
assert trace(True) == ["try", "except", "finally"]


def else_skipped():
    log = []
    try:
        return log
    except ValueError:
        pass
    else:
        log.append("else")  # try가 return으로 빠져나가면 else는 실행되지 않는다
    finally:
        log.append("finally")


assert else_skipped() == ["finally"]


ns = {}
with warnings.catch_warnings():
    warnings.simplefilter("ignore")  # 3.14는 finally 안의 return에 SyntaxWarning을 낸다
    exec("def finally_overrides():\n    try:\n        raise ValueError\n    finally:\n        return 42", ns)


def finally_raises():
    try:
        return 1
    finally:
        1 / 0


assert ns["finally_overrides"]() == 42                        # finally 안의 return이 try의 예외를 덮어쓴다
try:
    finally_raises()
    raise SystemExit("finally의 새 예외가 호출자에게 전달돼야 한다")
except ZeroDivisionError:
    pass


def finally_with_return():
    log = []
    try:
        return log
    finally:
        log.append("finally")  # return 값이 정해진 뒤에도 finally는 실행된다


assert finally_with_return() == ["finally"]
log = []
try:
    try:
        1 / 0
    finally:
        log.append("inner")
except ZeroDivisionError:
    log.append("outer")
assert log == ["inner", "outer"]                        # 잡히지 않은 예외도 finally를 거쳐 계속 전파된다
log = []
try:
    int("x")
except ValueError:
    log.append("first")
except Exception:
    log.append("second")
assert log == ["first"]                                 # 맞는 except는 위에서부터 하나만 실행
log = []
try:
    try:
        pass
    except ValueError:
        log.append("same try")
    else:
        int("z")  # else 안의 예외는 같은 try의 except가 잡지 않는다
except ValueError:
    log.append("outer")
assert log == ["outer"]


def bad():
    return 1 / 0


try:
    bad()
    raise SystemExit("함수 안의 예외는 호출한 쪽으로 전달돼야 한다")
except ZeroDivisionError:
    pass
for err, group in ((IndexError, LookupError), (KeyError, LookupError), (FileNotFoundError, OSError),
                   (UnboundLocalError, NameError)):
    assert issubclass(err, group)                       # 예외 종류의 계층(본문에는 넣지 않은 보충 확인)
assert issubclass(ValueError, Exception) and not issubclass(KeyboardInterrupt, Exception)
for src, name in (("int('3.5')", "ValueError"), ("[1, 2][2]", "IndexError"), ("{}['k']", "KeyError"),
                  ("1 + 'a'", "TypeError"), ("1 / 0", "ZeroDivisionError"), ("undefined_name", "NameError"),
                  ("None.upper()", "AttributeError"), ("float('x')", "ValueError")):
    try:
        eval(src)
        raise SystemExit("예외가 나야 한다")
    except Exception as e:
        assert type(e).__name__ == name                 # Q4: 자주 보는 예외 종류


def need_positive(n):
    if n < 0:
        raise ValueError("음수")
    return n


try:
    need_positive(-1)
    raise SystemExit("raise한 예외가 나야 한다")
except ValueError as e:
    assert e.args == ("음수",)

assert "민 80".split() == ["민", "80"] and "  a   b ".split() == ["a", "b"]
try:
    name, score = "호".split()
    raise SystemExit("언패킹 개수가 맞지 않아 ValueError여야 한다")
except ValueError:
    pass

try:
    exec("import math\nsqrt(16)", {})
    raise SystemExit("import math만으로 sqrt는 붙지 않아야 한다")
except NameError:
    pass                                                # 이론 1 흔한 오해
caught = False
try:
    try:
        raise KeyboardInterrupt
    except Exception:
        raise SystemExit("KeyboardInterrupt는 Exception이 아니다")
except KeyboardInterrupt:
    caught = True
assert caught
try:
    raise KeyboardInterrupt
except:  # 이론 2 흔한 오해: 맨 except는 Ctrl+C 신호까지 삼킨다
    pass
try:
    print(totl)  # 철자 오류
except:
    pass                                                # 맨 except는 NameError 버그도 숨긴다

with tempfile.TemporaryDirectory() as folder:
    path = Path(folder) / "memo.txt"
    assert path.name == "memo.txt" and path.suffix == ".txt" and path.stem == "memo" and not path.exists()
    with open(path, "w", encoding="utf-8") as f:
        f.write("가\n나\n")
    assert path.exists() and f.closed                   # 이론 3: with가 끝나면 닫힌다
    with open(path, "a", encoding="utf-8") as f:
        f.write("다\n")
    with open(path, encoding="utf-8") as f:              # 모드 생략은 "r"
        lines = list(f)
        assert lines == ["가\n", "나\n", "다\n"]         # 줄 끝에 "\n"이 붙어 있다
        assert f.read() == ""                           # 이미 끝까지 읽었다
    with open(path, "w", encoding="utf-8") as f:
        f.write("새\n")
    assert path.read_text(encoding="utf-8") == "새\n"   # Q3: "w"는 기존 내용을 지운다
    assert path.write_text("x\ny\n", encoding="utf-8") == 4
    assert path.read_text(encoding="utf-8").splitlines() == ["x", "y"]
    try:
        f.read()
        raise SystemExit("닫힌 파일을 읽으면 ValueError여야 한다")
    except ValueError:
        pass
    try:
        with open(path, encoding="utf-8") as g:
            raise KeyError("중간에 예외")
    except KeyError:
        pass
    assert g.closed                                     # Q5: 예외가 나도 with가 파일을 닫는다
    try:
        open(Path(folder) / "none.txt", encoding="utf-8")
        raise SystemExit("없는 파일은 FileNotFoundError여야 한다")
    except FileNotFoundError:
        pass
assert not Path(folder).exists() and not path.exists()  # 임시 폴더는 지워졌다
print("quiz ok")
