# Release brief without LangGraph

The app opens named source documents, saves Markdown revisions in SQLite, and publishes a selected revision to a local folder after confirmation. Run in a separate working directory per local project. The example uses synthetic sources and one operator.

Copy the repository's `.env.example` to `.env` and set `OPENAI_API_KEY` and `MODEL_ID` to a tool-capable model available to your account. From the repository root, run:

```sh
uv run --locked --env-file .env python -m experiments.brief_agent.raw draft
uv run --locked --env-file .env python -m experiments.brief_agent.raw revise
uv run --locked python -m experiments.brief_agent.raw publish --version 2
```

On a fresh database, the first two commands save `drafts/v1/brief.md` and `drafts/v2/brief.md`. The publish command shows the selected revision and asks for confirmation before writing `published/v2/brief.md`.

For the Agents SDK, add `--group sdk` to `uv run` and use `experiments.brief_agent.sdk` in place of `experiments.brief_agent.raw`. Set `MODEL_BASE_URL`, `MODEL_API_KEY`, and `MODEL_ID` for a non-OpenAI provider with an OpenAI-compatible Chat Completions endpoint and function calling. [Provider setup](https://openai.github.io/openai-agents-python/models/#non-openai-models)

Both adapters call a fixed source reader. Model-generated Python would run in a separate offline sandbox.
