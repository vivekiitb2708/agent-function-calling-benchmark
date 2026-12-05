"""Compare externally supplied trace batches without calling any provider.

Each JSONL row contains model, provider, run_id, case_id, response and optional
latency_ms, input_tokens, output_tokens. Measurements are supplied by the
collector; this module does not verify model identity or infer missing costs.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
from collections import Counter, defaultdict
from pathlib import Path
from statistics import median

from evaluator import evaluate


def reject_constant(token: str):
    raise ValueError(f"Non-standard JSON constant: {token}")


def unique_object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"Duplicate JSON key: {key}")
        result[key] = value
    return result


def read_records(raw: bytes) -> list[dict]:
    rows = []
    for line_no, line in enumerate(raw.decode("utf-8").splitlines(), 1):
        if not line.strip():
            continue
        try:
            row = json.loads(line, parse_constant=reject_constant, object_pairs_hook=unique_object)
            # Also reject overflowed JSON numbers such as 1e999.
            json.dumps(row, allow_nan=False)
            if not isinstance(row, dict):
                raise ValueError("expected object")
            rows.append(row)
        except (ValueError, TypeError) as exc:
            raise ValueError(f"Line {line_no}: {exc}") from exc
    return rows


def identifier(row: dict, field: str) -> str:
    value = row.get(field)
    if not isinstance(value, str) or not value.strip() or value != value.strip():
        raise ValueError(f"Invalid {field}")
    return value


def measurement(row: dict, field: str):
    value = row.get(field)
    if value is None:
        return None
    if field.endswith("_tokens"):
        if type(value) is not int or value < 0:
            raise ValueError(f"Invalid {field}")
    else:
        try:
            valid = type(value) in (int, float) and math.isfinite(value) and value >= 0
        except OverflowError:
            valid = False
        if not valid:
            raise ValueError(f"Invalid {field}")
    return value


def compare_runs(cases: list[dict], rows: list[dict]) -> dict:
    known = {c["id"] for c in cases}
    if len(known) != len(cases) or not known:
        raise ValueError("Dataset must have unique, nonempty case IDs")
    groups = defaultdict(dict)
    for row in rows:
        if not isinstance(row, dict):
            raise ValueError("Expected record object")
        key = tuple(identifier(row, f) for f in ("provider", "model", "run_id"))
        cid = identifier(row, "case_id")
        if cid not in known or cid in groups[key]:
            raise ValueError(f"Unknown or duplicate case ID: {cid}")
        if "response" not in row:
            raise ValueError("Missing response field; use null for failed collection")
        for field in ("latency_ms", "input_tokens", "output_tokens"):
            measurement(row, field)
        groups[key][cid] = row
    reports = []
    for (provider, model, run_id), group in sorted(groups.items()):
        scored = evaluate(cases, {cid: row["response"] for cid, row in group.items()})
        failures = Counter()
        for result in scored["cases"]:
            if result["passed"]:
                continue
            if result["id"] not in group or group[result["id"]]["response"] is None:
                failures["missing_response"] += 1
            else:
                for metric in ("tool_sequence", "arguments", "execution", "answer"):
                    if not result[metric]:
                        failures[metric] += 1
        stats = {}
        for field in ("latency_ms", "input_tokens", "output_tokens"):
            values = [measurement(row, field) for row in group.values()]
            values = [v for v in values if v is not None]
            stats[field] = {"observed": len(values)}
            if field == "latency_ms":
                stats[field]["median"] = median(values) if values else None
            else:
                stats[field]["total_observed"] = sum(values) if values else None
        reports.append({"provider": provider, "model": model, "run_id": run_id,
                        "submitted": len(group), "coverage": len(group) / len(cases),
                        "failure_flags": dict(sorted(failures.items())),
                        "measurements": stats, **scored})
    return {"source": "externally supplied traces; provenance unverified",
            "scoring": "legacy-exact-v1", "dataset_size": len(cases), "runs": reports}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--records", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    dataset = (Path(__file__).parent / "data/benchmark.json").read_bytes()
    raw = args.records.read_bytes()
    report = compare_runs(json.loads(dataset), read_records(raw))
    report["dataset_sha256"] = hashlib.sha256(dataset).hexdigest()
    report["input_sha256"] = hashlib.sha256(raw).hexdigest()
    args.output.write_text(json.dumps(report, indent=2, allow_nan=False) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
