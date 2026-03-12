import unittest
from main import run_decision_system
import json
import os

class TestWorkflowSystem(unittest.TestCase):
    def setUp(self):
        # Ensure a clean log for each test
        if os.path.exists("audit_log.json"):
            os.remove("audit_log.json")

    def test_happy_path(self):
        """Tests a successful loan approval."""
        data = {"income": 50000, "age": 30}
        result = run_decision_system("REQ-001", "loan_approval", data)
        self.assertIn(result["final_decision"], ["approve", "manual_review"])

    def test_idempotency(self):
        """Tests that duplicate requests return the same result without reprocessing."""
        data = {"income": 50000, "age": 30}
        first_run = run_decision_system("REQ-002", "loan_approval", data)
        second_run = run_decision_system("REQ-002", "loan_approval", data)
        self.assertEqual(first_run, second_run)

    def test_rule_failure(self):
        """Tests that failing a rule leads to a 'reject' state."""
        data = {"income": 10000, "age": 30} # Income too low
        result = run_decision_system("REQ-003", "loan_approval", data)
        self.assertEqual(result["final_decision"], "reject")

if __name__ == "__main__":
    unittest.main()