import asyncio
from collections.abc import Awaitable, Callable, Sequence
from dataclasses import dataclass


@dataclass(frozen=True)
class ReadCall:
    call_id: str
    source_id: str


@dataclass(frozen=True)
class ReadResult:
    call_id: str
    source_id: str
    content: str | None = None
    error: str | None = None


async def execute_reads(
    calls: Sequence[ReadCall],
    read_source: Callable[[str], Awaitable[str]],
    *,
    max_concurrency: int = 2,
    timeout: float = 2.0,
) -> list[ReadResult]:
    """Run independent reads with a per-batch limit and one result per call."""
    if max_concurrency < 1 or timeout <= 0:
        raise ValueError("Concurrency and timeout must be positive")
    if len({call.call_id for call in calls}) != len(calls):
        raise ValueError("Tool call IDs must be unique within a batch")

    slots = asyncio.Semaphore(max_concurrency)

    async def execute(call: ReadCall) -> ReadResult:
        async with slots:
            try:
                text = await asyncio.wait_for(read_source(call.source_id), timeout)
            except KeyError:
                return ReadResult(call.call_id, call.source_id, error="Source unavailable")
            except TimeoutError:
                return ReadResult(call.call_id, call.source_id, error="Read timed out")
            except OSError:
                return ReadResult(call.call_id, call.source_id, error="Read failed")
        return ReadResult(call.call_id, call.source_id, content=text)

    # A timeout starts when the read gets a slot. Results retain input order.
    return list(await asyncio.gather(*(execute(call) for call in calls)))
