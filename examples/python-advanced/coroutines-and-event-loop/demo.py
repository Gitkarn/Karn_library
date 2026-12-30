import asyncio


async def inspect_document(ready, release, trace):
    trace.append("검사 시작")
    ready.set()
    await release.wait()
    trace.append("검사 재개")
    return "제목"


async def main():
    trace = []
    ready, release = asyncio.Event(), asyncio.Event()
    coroutine = inspect_document(ready, release, trace)
    assert not trace and not ready.is_set()

    task = asyncio.create_task(coroutine)
    await ready.wait()
    assert trace == ["검사 시작"] and not task.done()
    trace.append("다른 작업 진행")
    release.set()
    result = await task
    assert trace == ["검사 시작", "다른 작업 진행", "검사 재개"]
    print(" → ".join(trace))
    print("결과:", result)


if __name__ == "__main__":
    asyncio.run(main())
