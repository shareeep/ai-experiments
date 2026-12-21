# AI experiments

Small projects for learning how AI applications call tools, keep state, and enforce permissions. Each experiment has its own folder and README.

- [Parallel tool calls](experiments/parallel_tools/) runs independent source reads with bounded concurrency. Start here for a keyless demo.
- [Release brief agent](experiments/brief_agent/) drafts, revises, and publishes a local Markdown file with plain Python or the OpenAI Agents SDK.
- [Lint playground](playground/) has a specimen that Ruff and Bandit flag for different reasons.

## Run the checks

Install [uv](https://docs.astral.sh/uv/getting-started/installation/) and Python 3.11 or newer.

```sh
uv sync --locked
uv run --locked python -m unittest discover -s tests -v
uv run --locked ruff check experiments tests
uv run --locked ruff format --check experiments tests
uv run --locked bandit -q -r experiments
```

The automated tests use synthetic data and mocked model calls. For the concurrency demo, run:

```sh
python -m experiments.parallel_tools.demo
```

For an optional live model run, copy `.env.example` to `.env` and set `OPENAI_API_KEY` and `MODEL_ID`. The repository ignores local environment files and generated briefs. Keep experiments that use real documents outside this public repository.
