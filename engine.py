import json
import operator
import time
import random

OPS = {
    ">=": operator.ge,
    "<=": operator.le,
    "==": operator.eq
}

class WorkflowEngine:
    def __init__(self, config_path):
        with open(config_path, 'r') as f:
            self.config = json.load(f)

    def simulate_external_check(self, provider_name):
        """
        Constraint: Simulate at least one external dependency [cite: 26]
        """
        # Simulate a 30% chance of a network failure
        if random.random() < 0.3:
            raise ConnectionError(f"External service {provider_name} is down!")
        return True

    def evaluate(self, workflow_id, user_data):
        workflow = self.config.get(workflow_id)
        current_stage = "initial_validation"
        trace = []

        while current_stage not in ["approve", "reject", "manual_review"]:
            stage_data = workflow[current_stage]
            
            # 1. Handle Rules Logic
            if "rules" in stage_data:
                for rule in stage_data["rules"]:
                    val = user_data.get(rule["field"])
                    passed = OPS[rule["op"]](val, rule["value"])
                    trace.append({"stage": current_stage, "rule": rule["name"], "passed": passed})
                    if not passed:
                        return "reject", trace
                current_stage = stage_data["on_success"]

            # 2. Handle External Dependency Logic [cite: 15, 26]
            elif stage_data.get("type") == "external":
                attempts = 0
                max_retries = 3
                while attempts < max_retries:
                    try:
                        self.simulate_external_check("Credit Bureau")
                        current_stage = stage_data["on_success"]
                        trace.append({"stage": "external_check", "status": "Success after retry"})
                        break
                    except ConnectionError as e:
                        attempts += 1
                        time.sleep(1) # Wait before retry
                        trace.append({"stage": "external_check", "retry": attempts, "error": str(e)})
                        if attempts == max_retries:
                            current_stage = "manual_review"

        return current_stage, trace