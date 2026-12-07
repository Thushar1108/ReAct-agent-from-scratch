# ReAct Agent from Scratch

A tool-using agent built in plain Python on a small local model (Qwen2.5 1.5B via Ollama), with an 80-task evaluation, a failure taxonomy, and a LangGraph rebuild for comparison.

## What is this about?

- A ReAct-style loop: the model replies with one JSON object, either a tool call or a final answer. The loop parses it, runs the tool, feeds the result back, and repeats until a final answer or a step budget (8).
- One tool, `calculator`, with a safe AST-based evaluator (no `eval` on arbitrary input).
- Typed errors (`BadJSON`, `BadShape`, `ToolNotFound`, `BadArgs`, `BadExpression`). The error class name is the failure label in the logs, and the message is sent back to the model.
- Every run is logged as JSONL: raw reply, parsed call, observation and error label for each step.
- Evaluation is deterministic (temperature 0, fixed seed) on 80 tasks with automatic checks (numeric match or substring match).

## Results

Model: `qwen2.5:1.5b`, temperature 0, seed 0, max 8 steps.

| | Hand-written loop | LangGraph |
|---|---|---|
| Success rate | 64 / 80 | 64 / 80 |
| Avg steps per task | 2.7 | 2.7 |
| Tasks hitting max steps | 11 | 11 |
| `BadJSON` errors | 35 | 35 |
| `BadExpression` errors | 30 | 30 |
| `ToolNotFound` errors | 6 | 6 |
| Tasks that used the tool when not needed | 14 | 14 |
| Lines of code (loop only) | 79 | 67 |

Both versions fail on exactly the same tasks, so the LangGraph port is behaviorally identical.

## Failure taxonomy

16 genuine agent failures out of 80 tasks, from the baseline run (`runs/baseline_v1_own.jsonl`).

| # | Failure type | Tasks | Count | What happens |
|---|---|---|---|---|
| 1 | Two JSON objects in one reply | 21, 27, 30, 40 | 4 | The first object is a correct tool call, followed by a guessed `final_answer`. The parser rejects the whole reply, and the model answers the error in prose until the step budget runs out. |
| 2 | Repeats the same failing call | 23, 72, 74 | 3 | The same invalid calculator expression (for example `sum([...])`, `gold.symbol`) eight times in a row, despite the error message. |
| 3 | Repeats a successful call | 5, 8 | 2 | The calculator returns the right result, and the model calls it again until the budget ends. |
| 4 | Format break, then invented tool | 17 | 1 | A plain-text reply, then repeated calls to a tool named `tool`. |
| 5 | Meaningless tool chain | 13 | 1 | Arbitrary calculator calls on a question that needs no math. |
| 6 | Dropped parentheses | 46, 56, 61, 68 | 4 | Wrong expression such as `45+15*3` for `(45+15)*3`. The calculator returns a plausible number, the model trusts it, and no error is raised. |
| 7 | Calculator misused for a fact | 36 | 1 | Applied a wrong formula and answered 1440 instead of 360. |


## Key findings

- **Most step-budget failures are recovery failures.** In the four "two objects" tasks the first tool call was correct, but all-or-nothing parsing turned it into an eight-step failure.
- **Four wrong answers had no error label at all.** Dropped parentheses give a valid call and a plausible result, so only the expected answer reveals them.
- **Error messages help only partly.** The agent recovered after a single `BadExpression` on several tasks (11, 18, 19, 20, 24, 60), but looped on others (23, 72, 74).

## LangGraph vs hand-written loop

- Same model, prompt, parser and tools; only the loop is replaced by a `StateGraph` with one node and a conditional edge.
- **Simplified:** loop control becomes an explicit routing function, and state updates are merged by the framework instead of appended by hand. The step limit can also be enforced through `recursion_limit`.
- **Hid or added:** a state schema with reducers (without `Annotated[list, operator.add]`, the message and step lists get overwritten instead of appended), a second step limit to keep consistent with my own, and a graph-building and `invoke` wrapper around what was a plain `for` loop. The whole agent runs inside one `invoke` call, so debugging means reading the saved trajectories instead of stepping through my own loop.
- **Verdict:** both versions produce identical results on all 80 tasks, so the framework changes no behavior. For a single-tool, single-node agent the hand-written loop is shorter and easier to debug. LangGraph would start to pay off with multiple nodes (for example a planner and a critic), branching, persistence or streaming.

## Repo layout

```
agent/
├── llm_client.py        # chat(messages) -> text, via Ollama's HTTP API
├── tools.py             # TOOLS registry, calculator, run_tool, error classes
├── parser.py            # parse(text) -> tool call | final answer, or BadJSON / BadShape
├── loop.py              # system prompt and run_agent()
├── lang_agent.py        # same agent as a LangGraph graph
├── tasks.jsonl          # 80 evaluation tasks
├── eval.py              # runs all tasks, scores them, writes runs/*.jsonl
├── analyze.py           # optional: failure-label counts and trajectory viewer
└── runs/                # saved evaluation runs
```

## Run it

```
pip install -r requirements.txt
ollama pull qwen2.5:1.5b
pip install requests langgraph
python eval.py        # hand-written loop
python eval.py lg     # LangGraph version
```

## Limitations and next steps

- One tool and a 1.5B model, so many failures come from the model's weakness at tool calling.
- The task set doubles as the baseline for the next project: fine-tuning a small model for tool calling and re-running this same evaluation.