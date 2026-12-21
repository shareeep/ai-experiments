import asyncio
from time import perf_counter

from .batch import ReadCall, execute_reads

SOURCES = {
    "release-notes": "The dashboard ships behind a feature flag.",
    "incident-42": "Login retries resolved the failure for new sessions.",
}


async def read_demo_source(source_id: str) -> str:
    # Stand-in for an async request to an authorized document store.
    await asyncio.sleep(0.25)
    return SOURCES[source_id]


async def main() -> None:
    calls = [ReadCall("call-1", "release-notes"), ReadCall("call-2", "incident-42")]
    for limit in (1, 2):
        start = perf_counter()
        results = await execute_reads(calls, read_demo_source, max_concurrency=limit)
        print(f"{limit} slot(s): {perf_counter() - start:.2f}s")
        for result in results:
            print(f"  {result.call_id} -> {result.source_id}: {result.content or result.error}")


if __name__ == "__main__":
    asyncio.run(main())
