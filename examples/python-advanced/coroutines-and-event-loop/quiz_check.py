import asyncio
from threading import get_ident


async def value(trace):
    trace.append("실행")
    return 42


async def gated_value(ready, release):
    ready.set()
    await release.wait()
    return "제목"


async def main():
    # Q1: 코루틴 함수를 호출한 직후에는 본문이 실행되지 않는다.
    trace = []
    coroutine = value(trace)
    assert not trace
    assert await coroutine == 42 and trace == ["실행"]

    # Q2: 이미 끝난 Future를 기다려 값에 접근할 수 있다.
    loop = asyncio.get_running_loop()
    future = loop.create_future()
    future.set_result("준비됨")
    assert await future == "준비됨"

    # Q3: 작업 재개 조건을 이벤트로 확인한다.
    ready, release = asyncio.Event(), asyncio.Event()
    task = asyncio.create_task(gated_value(ready, release))
    await ready.wait()
    assert not task.done()
    release.set()
    assert await task == "제목"

    # Q4: 루프 스레드에서 asyncio.run을 중첩하면 오류가 난다.
    nested = value(trace)
    try:
        asyncio.run(nested)
    except RuntimeError:
        assert trace == ["실행"]
    else:
        raise AssertionError("실행 중인 루프에 asyncio.run을 중첩했습니다")
    finally:
        nested.close()
    assert await value(trace) == 42 and trace == ["실행", "실행"]

    # Q5: to_thread에 넘긴 동기 함수는 루프 스레드 밖에서 실행된다.
    loop_thread = get_ident()
    assert await asyncio.to_thread(get_ident) != loop_thread


if __name__ == "__main__":
    asyncio.run(main())
    print("퀴즈 확인 완료")
