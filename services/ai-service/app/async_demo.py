import asyncio


async def sample_request(name: str, delay: int) -> str:
    print(f"Request-{name} Started.")
    await asyncio.sleep(delay)
    print(f"Request-{name} completed.")
    return "result{name}"


async def main() -> None:
    task2 = asyncio.create_task(sample_request("B", 3))
    task1 = asyncio.create_task(sample_request("A", 2))

    result = await asyncio.gather(task1, task2)
    print(f"Final result: {result}")
    


if __name__ == '__main__':
    asyncio.run(main())
    