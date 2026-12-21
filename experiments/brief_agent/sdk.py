import os

from agents import (
    Agent,
    AsyncOpenAI,
    OpenAIChatCompletionsModel,
    RunContextWrapper,
    Runner,
    function_tool,
    set_tracing_disabled,
)

from .brief import INSTRUCTIONS, main
from .brief import read_source as get_source


@function_tool
def read_source(ctx: RunContextWrapper[list[str]], source_id: str) -> str:
    """Read an approved document by its source ID."""
    return get_source(source_id, ctx.context)


def generate(prompt, allowed_ids):
    model = os.environ["MODEL_ID"]
    if base_url := os.environ.get("MODEL_BASE_URL"):
        client = AsyncOpenAI(base_url=base_url, api_key=os.environ["MODEL_API_KEY"])
        model = OpenAIChatCompletionsModel(model=model, openai_client=client)

    set_tracing_disabled(True)
    agent = Agent[list[str]](
        name="Release brief",
        model=model,
        instructions=INSTRUCTIONS,
        tools=[read_source],
    )
    return Runner.run_sync(agent, prompt, context=allowed_ids, max_turns=8).final_output


if __name__ == "__main__":
    main(generate)
