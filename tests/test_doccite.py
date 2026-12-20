import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from src import doccite


class AuditTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.records = doccite.load_records()

    def test_fixture_regressions(self):
        for suite in doccite.SUITES:
            with self.subTest(suite=suite):
                self.assertTrue(all(row["matches_expected"] for row in doccite.grade_suite(suite, self.records)))

    def test_true_claim_with_wrong_genuine_passage_is_rejected(self):
        rows = {row["id"]: row for row in doccite.grade_suite("break", self.records)}
        result = rows["B01"]
        self.assertEqual(result["baseline"], "accept")
        self.assertEqual(result["mechanical"], "exact")
        self.assertEqual(result["support"], "unsupported")
        self.assertEqual(result["decision"], "reject")

    def test_range_binding_rejects_authentic_quote_with_wrong_offsets(self):
        rows = {row["id"]: row for row in doccite.grade_suite("break", self.records)}
        result = rows["B02"]
        self.assertEqual(result["baseline"], "accept")
        self.assertEqual(result["mechanical"], "range_or_quote_mismatch")
        self.assertEqual(result["support"], "not_evaluated")

    def test_novel_tuple_cannot_inherit_support(self):
        rows = {row["id"]: row for row in doccite.grade_suite("break", self.records)}
        result = rows["B03"]
        self.assertEqual(result["baseline"], "accept")
        self.assertEqual(result["support"], "unlabeled")
        self.assertEqual(result["decision"], "review")

    def test_noninteger_or_empty_citations_fail_contract(self):
        for citation in (
            {"passage_id": "sdk-install", "start": True, "end": 4, "quote": "pip"},
            {"passage_id": "sdk-install", "start": 1, "end": 4, "quote": "  "},
        ):
            with self.subTest(citation=citation), self.assertRaises(doccite.GateError):
                doccite.citation_shape(citation)

    def test_false_accept_rate_only_counts_labeled_invalid_answers(self):
        honest = doccite.metrics(doccite.grade_suite("honest", self.records))
        self.assertEqual(honest["known_invalid_answer_rows"], 3)
        self.assertEqual(honest["substring_only_false_accepts"], 2)
        self.assertEqual(honest["two_gate_false_accepts"], 0)
        self.assertEqual(honest["accepted_refusal_rows"], 2)
        adversarial = doccite.metrics(doccite.grade_suite("break", self.records))
        self.assertEqual(adversarial["known_invalid_answer_rows"], 4)
        self.assertEqual(adversarial["human_review_rows"], 1)

    @patch.object(doccite, "write_run")
    @patch.object(doccite, "privacy_gate", side_effect=doccite.GateError("Mock staged-data flag."))
    def test_privacy_failure_withholds_findings_and_writes_audit(self, _privacy, write_run):
        self.assertEqual(doccite.run_audit("honest"), 2)
        report = write_run.call_args.args[0]
        self.assertEqual(report["status"], "ERROR")
        self.assertEqual(report["privacy_gate"], "FAIL")
        self.assertEqual(report["honesty_gate"], "NOT_RUN")
        self.assertEqual(report["rows"], [])
        self.assertIsNone(report["metrics"])

    @patch.object(doccite, "write_run")
    @patch.object(doccite, "load_records", side_effect=doccite.GateError("Mock snapshot drift."))
    @patch.object(doccite, "privacy_gate")
    def test_honesty_failure_withholds_findings_and_writes_audit(self, _privacy, _records, write_run):
        self.assertEqual(doccite.run_audit("honest"), 2)
        report = write_run.call_args.args[0]
        self.assertEqual(report["status"], "ERROR")
        self.assertEqual(report["privacy_gate"], "PASS")
        self.assertEqual(report["honesty_gate"], "FAIL")
        self.assertEqual(report["rows"], [])
        self.assertIsNone(report["metrics"])

    @patch.object(doccite, "write_run")
    @patch.object(doccite, "privacy_gate")
    def test_candidate_review_has_no_benchmark_metrics_or_input_path(self, _privacy, write_run):
        rows = {row["id"]: row for row in doccite.grade_suite("break", self.records)}
        with TemporaryDirectory() as directory:
            path = Path(directory) / "candidate.json"
            path.write_text(json.dumps(rows["B03"]["candidate"]), encoding="utf-8")
            self.assertEqual(doccite.run_audit("honest", path), 0)
            report = write_run.call_args.args[0]
            self.assertNotIn(str(path), json.dumps(report))
        self.assertEqual(report["rows"][0]["decision"], "review")
        self.assertIsNone(report["metrics"])

    def test_candidate_privacy_scan_tests_decoded_text(self):
        with TemporaryDirectory() as directory:
            path = Path(directory) / "candidate.json"
            path.write_text(r'{"claim":"blocked\u0040example.invalid"}', encoding="utf-8")
            with self.assertRaisesRegex(doccite.GateError, "email address"):
                doccite.read_candidate(path)


if __name__ == "__main__":
    unittest.main()
