# Parallel tool calls

The model may request several tool calls in one response. Your app decides which can overlap. This experiment overlaps two independent reads for a release brief and sends results back with the original call IDs.

```sh
python -m experiments.parallel_tools.demo
```

The demo runs the same two 250 ms reads with one slot and then two. Expect about 0.50 s and 0.25 s on an idle system. The automated tests use events to prove overlap without comparing wall-clock times.

For an optional live run, configure `.env` from the root example and run:

```sh
uv run --locked --env-file .env python -m experiments.parallel_tools.live
```

`parallel_tool_calls=True` allows a batch. The model may still issue one request at a time. The adapter submits each result as a `function_call_output` with its original `call_id`. The API stores responses for continuation within the live demo. Use the synthetic fixtures for this run. [OpenAI function calling](https://developers.openai.com/api/docs/guides/function-calling)

Open independent, authorized sources in parallel. Wait for results before writing a draft that depends on them. Serialize changes to the same artifact or enforce version checks. Publish after approval tied to a specific version and destination. The semaphore limits one batch; a server with many concurrent requests also needs a shared limit for its upstream resources.
