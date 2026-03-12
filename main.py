import uuid
import json
from engine import WorkflowEngine

# Initialize the engine with your config file
engine = WorkflowEngine("config.json")

def run_decision_system(request_id, workflow_type, user_data):
    # Idempotency Check: Load existing logs to see if we've seen this ID
    try:
        with open("audit_log.json", "r") as f:
            logs = json.load(f)
    except (FileNotFoundError, json.JSONDecodeError):
        logs = []

    # Check if request_id already exists 
    for entry in logs:
        if entry["request_id"] == request_id:
            print(f"Duplicate Request: {request_id}. Returning cached decision.")
            return entry

    # Process if new [cite: 5, 10]
    decision, trace = engine.evaluate(workflow_type, user_data)
    
    # Create the Audit Record [cite: 13, 14, 28]
    audit_entry = {
        "request_id": request_id,
        "workflow": workflow_type,
        "final_decision": decision,
        "rule_trace": trace,
        "timestamp": "2026-03-12T13:51:00" # Use actual timestamp in production
    }

    # Save to audit_log.json [cite: 13, 50]
    logs.append(audit_entry)
    with open("audit_log.json", "w") as f:
        json.dump(logs, f, indent=4)

    return audit_entry

# Simulate a request
if __name__ == "__main__":
    sample_id = "REQ-101"
    data = {"income": 45000, "age": 25}
    
    result = run_decision_system(sample_id, "loan_approval", data)
    print(f"Final Outcome: {result['final_decision']}")