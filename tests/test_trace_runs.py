import unittest

from trace_runs import compare_runs, read_records

CASE = dict(id="x", category="math", expected_calls=[dict(name="add", arguments=dict(a=2, b=3))], expected_answer=5)
GOOD = dict(calls=CASE["expected_calls"], answer=5)


def row(**overrides):
    return dict(dict(provider="external", model="example", run_id="run-1", case_id="x", response=GOOD), **overrides)


class TraceRunsTests(unittest.TestCase):
    def test_grouping(self):
        report = compare_runs([CASE], [row(latency_ms=25, input_tokens=10), row(model="other", response=None)])
        first, second = report["runs"]
        self.assertEqual(first["overall"]["passed"], 1.0)
        self.assertEqual(first["measurements"]["latency_ms"]["median"], 25)
        self.assertIsNone(first["measurements"]["output_tokens"]["total_observed"])
        self.assertEqual(second["failure_flags"], {"missing_response": 1})

    def test_missing_case_denominator(self):
        report = compare_runs([CASE, dict(CASE, id="y")], [row()])["runs"][0]
        self.assertEqual(report["coverage"], 0.5)
        self.assertEqual(report["overall"]["passed"], 0.5)

    def test_duplicate_and_unknown(self):
        for rows in ([row(), row()], [row(case_id="unknown")]):
            with self.assertRaises(ValueError):
                compare_runs([CASE], rows)

    def test_invalid_measurements(self):
        for value in (-1, True, 1.5, "12"):
            with self.assertRaises(ValueError):
                compare_runs([CASE], [row(input_tokens=value)])

    def test_json_rejects_nonfinite_duplicate_and_overflow(self):
        for raw in (b'{"x": NaN}', b'{"x": 1, "x": 2}', b'{"x": 1e999}', b'[]'):
            with self.assertRaises(ValueError):
                read_records(raw)

    def test_blank_lines(self):
        self.assertEqual(read_records(b'\n{"x": 1}\n\n'), [{"x": 1}])

    def test_failure_flags(self):
        result = compare_runs([CASE], [row(response=dict(GOOD, answer=6))])["runs"][0]
        self.assertEqual(result["failure_flags"], {"answer": 1})

    def test_multiple_runs_same_model(self):
        self.assertEqual(len(compare_runs([CASE], [row(), row(run_id="run-2")])["runs"]), 2)
