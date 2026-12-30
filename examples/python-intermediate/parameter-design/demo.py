def shared_log(entry, /, *, log=[]):
    log.append(entry)
    return log


def record(entry, /, *, log=None):
    if log is None:
        log = []
    log.append(entry)
    return log


print("공유 기본값:", shared_log("open"), shared_log("close"))
print("호출별 목록:", record("open"), record("close"))
existing = []
try:
    record("save", existing)
except TypeError as error:
    print("잘못된 호출:", type(error).__name__)
    print("복구:", record("save", log=existing))
print("같은 목록:", record("close", log=existing) is existing)
