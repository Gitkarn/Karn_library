import asyncio


async def put_second(queue, reached_put):
    reached_put.set()
    await queue.put("second.md")


async def main():
    queue = asyncio.Queue(maxsize=1)
    await queue.put("first.md")
    reached_put = asyncio.Event()

    async with asyncio.TaskGroup() as group:
        pending = group.create_task(put_second(queue, reached_put))
        await reached_put.wait()
        assert queue.full() and not pending.done()

        first = await queue.get()
        queue.task_done()
        await pending
        second = await queue.get()
        assert queue.empty()
        queue.task_done()
        await queue.join()

    assert (first, second) == ("first.md", "second.md")
    print("가득 찬 큐에서 생산자가 대기")
    print("빈자리가 생긴 뒤 두 항목 처리 완료")


if __name__ == "__main__":
    asyncio.run(main())
