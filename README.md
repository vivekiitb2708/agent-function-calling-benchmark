# AI Agent & Function Calling Evaluation Framework

[![Python Tests](https://github.com/vivekiitb2708/agent-function-calling-benchmark/actions/workflows/tests.yml/badge.svg)](https://github.com/vivekiitb2708/agent-function-calling-benchmark/actions/workflows/tests.yml)

A dependency-free Python benchmark for evaluating recorded function-call traces against deterministic references. This AI-assisted portfolio starter is designed for learning and extension, not a claim of independent professional engineering or live-model performance.

## Quick start (Python 3.10+)

Extract the project, open a terminal in the folder, then run:

```sh
python -m unittest discover -s tests -v
python evaluator.py --demo --output report.json
python evaluator.py --export-prompts --output prompts.json
```

On Windows use `py` instead of `python` if necessary. No API key, paid service or pip install is required. The demo creates synthetic oracle-derived responses and injects three errors. It passes 57/60 cases (95%); this is a scorer sanity check, **not an AI model accuracy result**.

## Design

60 deterministic synthetic tasks: 10 arithmetic, 10 conversion, 10 date, 20 dependent workflows, 5 no-tool and 5 clarification tasks. Six simulated tools cover integer addition/multiplication, length conversion, date arithmetic, inventory and shipping. No real orders or external actions occur.

The evaluator checks exact ordered tool names, argument names/types/values, local execution and exact final answers. A task passes only when all four checks pass. Execution measures whether supplied calls can execute, not whether they are appropriate; an empty valid trace executes vacuously. Missing responses fail all checks. Category and overall scores are fractions over all tasks, including missing responses.

## Evaluate externally collected responses

`data/prompts.json` contains task prompts and provider-neutral tool schemas without reference answers. Supply these to your chosen model using its documented tool interface. For multi-step tasks, execute requested tools and return their outputs to the model before collecting subsequent calls. Save the ordered trace and final answer for each case. The adapter/collection loop is not implemented here.

Example `responses.json` (a partial submission; unsubmitted cases count as failures):

```json
{
  "case-001": {"calls": [{"name": "add", "arguments": {"a": -3, "b": 1}}], "answer": -2}
}
```

```sh
python evaluator.py --responses responses.json --output report.json
```

Use a JSON number for numerical answers, a string for textual answers, and an empty calls array when no tool is needed. Provider-specific function argument strings must be decoded to objects before submission. Never include API keys in GitHub files. Record model ID, date, settings and collection methodology separately when publishing real results.

## Files

- `tools.py`: simulated tools, argument validation and schemas.
- `generate_dataset.py`: deterministic reference tasks; regenerate with `python generate_dataset.py`.
- `evaluator.py`: strict scoring, reporting, demo and prompt export.
- `data/benchmark.json`: reference cases and answers.
- `data/prompts.json`: answer-free input for model evaluation.
- `data/demo_report.json`: synthetic demonstration results.
- `tests/test_evaluator.py`: automated correctness and failure-path tests.
- `.github/workflows/tests.yml`: CI configuration (successful GitHub Actions run verified).
- `LEARNING_GUIDE.md`: walkthrough, interview preparation and personal contribution exercises.

## Limitations

The data is templated, small and public; this is not a hidden generalization benchmark. Strict traces reject alternative valid call plans, argument order is ignored for objects but tool order is enforced, and exact answers reject equivalent natural-language paraphrases. There is no live API integration, automatic agent loop, latency/cost evaluation or independent proof that a model actually consumed tool outputs. The evaluator replays supplied calls but cannot establish causal tool usage. No production claims are made. JSON inputs should be trusted, finite and reasonably sized. The dataset generator and evaluator use related arithmetic assumptions; independent manual checks and new held-out cases would improve confidence.

## Contributions

Initial implementation, synthetic data and tests were generated with AI assistance. Add a dated record of your own modifications, tests and analysis as you complete the learning exercises. Keep this provenance accurate.


## Continuous integration

Successful GitHub Actions run verified; synthetic demo is not model accuracy. The badge above tracks the current workflow; passing tests do not establish real-world model performance or independent authorship.
