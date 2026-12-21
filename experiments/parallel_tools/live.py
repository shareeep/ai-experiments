import asyncio
import json
import os

from openai import AsyncOpenAI

from .batch import ReadCall, execute_reads
from .demo import read_demo_source

TOOLS = [
    {
        "type": "function",
        "name": "read_source",
        "description": "Read an approved source by ID: release-notes or incident-42.",
        "strict": True,
        "parameters": {
            "type": "object",
            "properties": {"source_id": {"type": "string"}},
            "required": ["source_id"],
            "additionalProperties": False,
        },
    }
]


async def summarize(client: AsyncOpenAI, model: str) -> str:
    pending = (
        "Read both release-notes and incident-42. Write two bullets with source IDs. "
        "You may request the sources in the same turn."
    )
    previous_id = None
    for _ in range(6):
        response = await client.responses.create(
            model=model,
            tools=TOOLS,
            parallel_tool_calls=True,
            input=pending,
            previous_response_id=previous_id,
            store=True,
        )
        if response.status != "completed":
            raise RuntimeError(f"Response ended with {response.status}")
        calls = []
        for item in response.output:
            if item.type != "function_call":
                continue
            if item.name != "read_source":
                raise RuntimeError(f"Unexpected tool: {item.name}")
            calls.append(ReadCall(item.call_id, json.loads(item.arguments)["source_id"]))

        if not calls:
            if not response.output_text:
                raise RuntimeError("Model returned no summary")
            return response.output_text

        print(f"Model requested {len(calls)} read(s) this turn.")
        results = await execute_reads(calls, read_demo_source)
        pending = [
            {
                "type": "function_call_output",
                "call_id": result.call_id,
                "output": json.dumps(
                    {
                        "source_id": result.source_id,
                        "content": result.content,
                        "error": result.error,
                    }
                ),
            }
            for result in results
        ]
        previous_id = response.id

    raise RuntimeError("Model turn limit exceeded")


async def main() -> None:
    async with AsyncOpenAI() as client:
        print(await summarize(client, os.environ["MODEL_ID"]))


if __name__ == "__main__":
    asyncio.run(main())
