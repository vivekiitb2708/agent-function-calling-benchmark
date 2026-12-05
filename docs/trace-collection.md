# External trace collection and comparison

The original evaluator remains deterministic and uses simulated tools. The new JSONL importer groups results by provider, model and run ID, counts missing benchmark cases as failures, rejects duplicate IDs and invalid measurements, and reports supplied latency and token observations without inventing costs.

Run: `python trace_runs.py --records traces.jsonl --output comparison.json`. Each line is a JSON object with provider, model, run_id, case_id, response (the existing calls/answer format, or null), and optional latency_ms, input_tokens, output_tokens. The input and dataset SHA-256 digests identify the exact report inputs. Failure flags can overlap. Coverage counts submitted records, including failed collections; pass rate uses all benchmark cases. Metrics use only observed values.

## Ownership exercise (pending)
Export prompts using the existing evaluator. Collect actual responses for at least ten cases from each of two models using an approved method. Preserve exact model IDs, collection dates, tool outputs and raw responses locally, removing secrets before publication. Explain which errors were caused by schema mismatch versus tool behavior versus final-answer generation. No model was contacted by this change; no live results are claimed. Parallel calls, recovery, semantic judging and provider-specific adapters remain future work.
