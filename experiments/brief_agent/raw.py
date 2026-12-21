import json
import os

from openai import OpenAI

from .brief import INSTRUCTIONS, main, read_source

SOURCE_TOOL = {
    "type": "function",
    "name": "read_source",
    "description": "Read an approved document by its source ID.",
    "strict": True,
    "parameters": {
        "type": "object",
        "properties": {"source_id": {"type": "string"}},
        "required": ["source_id"],
        "additionalProperties": False,
    },
}


def generate(prompt, allowed_ids):
    client = OpenAI()
    pending = prompt
    previous_id = None
    for _ in range(8):
        response = client.responses.create(
            model=os.environ["MODEL_ID"],
            instructions=INSTRUCTIONS,
            tools=[SOURCE_TOOL],
            parallel_tool_calls=False,
            input=pending,
            previous_response_id=previous_id,
            store=True,
        )
        if response.status != "completed":
            raise RuntimeError(f"Model response ended with {response.status}")
        calls = [item for item in response.output if item.type == "function_call"]
        if not calls:
            return response.output_text

        pending = []
        for call in calls:
            if call.name != "read_source":
                raise RuntimeError(f"Unknown tool: {call.name}")
            source_id = json.loads(call.arguments)["source_id"]
            pending.append(
                {
                    "type": "function_call_output",
                    "call_id": call.call_id,
                    "output": read_source(source_id, allowed_ids),
                }
            )
        previous_id = response.id

    raise RuntimeError("Model turn limit exceeded")


if __name__ == "__main__":
    main(generate)
