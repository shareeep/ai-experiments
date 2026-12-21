# Lint playground

The main checks scope to `experiments/` and `tests/`. The specimen in this folder is intended to produce findings.

```sh
uv run --locked ruff check playground/specimen.py
uv run --locked bandit --ignore-nosec playground/specimen.py
uv run --locked ruff check --extend-select SIM experiments tests
uv run --locked ruff check --show-settings experiments/parallel_tools/batch.py
```

Compare Ruff's unused-import finding with Bandit's warning about using an assertion as an input check. Try replacing the assertion with a normal conditional and raising `ValueError`. Use Ruff's `--diff` with `--fix` to preview fixes while you decide which rules to keep.
