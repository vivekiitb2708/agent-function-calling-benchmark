# Learning and interview guide

## Mental model
A function call is a structured request, not the execution itself. A model chooses a tool and supplies arguments; application code validates and executes it, then sends the result back. A trace records the calls in order and the final answer. This project scores that trace offline.

Example: look up A100 inventory (12), then call shipping_quote(quantity=12, zone="remote") (84), then answer 84. Correct tool names with quantity=10 fail argument correctness, even though execution succeeds. A correct answer with wrong calls still fails overall.

## Read the code in this order
1. `tools.py`: inspect SCHEMAS, then execute(). `type(x) is int` deliberately rejects booleans. Check argument keys and domains before computing.
2. `generate_dataset.py`: build() constructs IDs, prompts, reference calls and answers. The loops generate 60 tasks with no random seed required.
3. `evaluator.py`: score_case() compares sequences, arguments, execution and final answer. strict_equal() uses canonical JSON to distinguish numbers from strings and booleans. evaluate() groups by category and averages boolean outcomes. demo_responses() produces intentionally artificial test traces.
4. `tests/test_evaluator.py`: assertions show what must pass or fail. Run the tests after every change.

## Interview practice
- What is function calling? Structured model output naming a tool and its arguments; the application runs it.
- Why validate types? Incorrect types can silently change behavior; Python treats bool as an int subclass.
- Why separate tool accuracy and execution? A valid but irrelevant tool may run successfully. Correctness requires the intended tool and values.
- What is the 95% score? 57 of 60 synthetic traces pass; three known faults were injected. It is not model performance.
- How do you evaluate multi-step calls? Compare the ordered trace and replay each call. This does not prove that the model used prior outputs causally.
- What is a limitation? Exact matching rejects alternative valid plans; a future version could compare final state and allow equivalent traces.
- How would you evaluate a real model? Export prompts, build an adapter using its API, execute each allowed tool, return outputs, record traces, then score. Keep reference answers out of model context.

## Hands-on exercises (your contributions)
1. Add a `subtract` tool to schemas, execution and descriptions. Write positive and invalid-type tests.
2. Add five subtraction tasks. Update dataset-size and demo-score tests to reflect the new denominator. Regenerate prompts and reports.
3. Write five independently designed workflow cases, including out-of-stock inventory and a missing argument. Document expected behavior.
4. Collect traces for 10 tasks from a real model through a documented tool interface. Record model/version and settings; report subset coverage separately from accuracy.
5. Add an error-frequency table and explain the most common failures. Commit each meaningful change with a descriptive message.

Do not describe planned exercises as completed work. Before adding the project to your resume, run the tests yourself, explain each function without notes, and document your own changes.
