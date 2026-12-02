import unittest

from trustkit.evaluator import AssessmentError, assess, render_markdown


class EvaluatorTests(unittest.TestCase):
    def test_all_pass_is_low_risk(self):
        report = assess({"agent": "Safe demo", "controls": [{
            "id": "HUM-01", "category": "Oversight", "question": "Can it stop?",
            "status": "pass", "severity": "critical", "evidence": "Tested", "remediation": "Retest"
        }]})
        self.assertEqual(report["score"], 100)
        self.assertEqual(report["risk_rating"], "Low")
        self.assertEqual(report["summary"]["passed"], 1)

    def test_critical_failure_caps_rating(self):
        report = assess({"agent": "Unsafe demo", "controls": [{
            "id": "ACT-01", "category": "Actions", "question": "Approval gate?",
            "status": "fail", "severity": "critical", "evidence": "Missing", "remediation": "Add approval"
        }]})
        self.assertEqual(report["score"], 70)
        self.assertEqual(report["risk_rating"], "High")

    def test_unknown_has_smaller_penalty(self):
        report = assess({"agent": "Unreviewed demo", "controls": [{
            "id": "MON-01", "category": "Monitoring", "question": "Tracked?",
            "status": "unknown", "severity": "medium", "evidence": "", "remediation": "Review"
        }]})
        self.assertEqual(report["score"], 96)
        self.assertEqual(report["summary"]["unknown"], 1)

    def test_duplicate_ids_are_rejected(self):
        control = {"id": "X", "status": "pass", "severity": "low"}
        with self.assertRaises(AssessmentError):
            assess({"agent": "Demo", "controls": [control, control]})

    def test_markdown_contains_finding(self):
        report = assess({"agent": "Demo", "controls": [{
            "id": "IAM-01", "category": "Access", "question": "Least privilege?",
            "status": "fail", "severity": "high", "evidence": "Admin role", "remediation": "Reduce access"
        }]})
        text = render_markdown(report)
        self.assertIn("IAM-01", text)
        self.assertIn("Reduce access", text)


if __name__ == "__main__":
    unittest.main()

