import asyncio
import unittest
from types import SimpleNamespace

from experiments.parallel_tools.batch import ReadCall, execute_reads
from experiments.parallel_tools.live import summarize


class ParallelToolsTests(unittest.IsolatedAsyncioTestCase):
    async def test_two_reads_overlap_and_keep_call_ids(self):
        first_entered = asyncio.Event()
        second_entered = asyncio.Event()

        async def read(source_id):
            if source_id == "first":
                first_entered.set()
                await second_entered.wait()
            else:
                second_entered.set()
                await first_entered.wait()
            return source_id.upper()

        calls = [ReadCall("a", "first"), ReadCall("b", "second")]
        results = await asyncio.wait_for(execute_reads(calls, read), timeout=1)
        self.assertEqual(
            [(r.call_id, r.content) for r in results], [("a", "FIRST"), ("b", "SECOND")]
        )

    async def test_one_slot_serializes_and_failed_read_does_not_hide_success(self):
        active = 0
        peak = 0

        async def read(source_id):
            nonlocal active, peak
            active += 1
            peak = max(peak, active)
            try:
                await asyncio.sleep(0)
                if source_id == "blocked":
                    raise KeyError(source_id)
                return "allowed"
            finally:
                active -= 1

        calls = [ReadCall("a", "blocked"), ReadCall("b", "allowed")]
        first, second = await execute_reads(calls, read, max_concurrency=1)
        self.assertEqual(peak, 1)
        self.assertEqual(first.error, "Source unavailable")
        self.assertEqual(second.content, "allowed")

    async def test_timeout_is_returned_by_call_id(self):
        async def read(_source_id):
            await asyncio.Event().wait()

        (result,) = await execute_reads([ReadCall("slow", "source")], read, timeout=0.01)
        self.assertEqual(result.call_id, "slow")
        self.assertEqual(result.error, "Read timed out")

    async def test_model_receives_the_whole_batch_with_original_ids(self):
        requested = [
            SimpleNamespace(
                type="function_call",
                name="read_source",
                call_id="r",
                arguments='{"source_id":"release-notes"}',
            ),
            SimpleNamespace(
                type="function_call",
                name="read_source",
                call_id="i",
                arguments='{"source_id":"incident-42"}',
            ),
        ]
        requests = []

        async def create(**kwargs):
            requests.append(kwargs)
            if len(requests) == 1:
                return SimpleNamespace(status="completed", output=requested, id="first")
            return SimpleNamespace(status="completed", output=[], output_text="Summary")

        client = SimpleNamespace(responses=SimpleNamespace(create=create))
        self.assertEqual(await summarize(client, "example-model"), "Summary")
        self.assertTrue(requests[0]["parallel_tool_calls"])
        follow_up = requests[1]
        self.assertEqual(follow_up["previous_response_id"], "first")
        self.assertEqual([item["call_id"] for item in follow_up["input"]], ["r", "i"])
        self.assertIn("feature flag", follow_up["input"][0]["output"])
        self.assertIn("Login retries", follow_up["input"][1]["output"])
