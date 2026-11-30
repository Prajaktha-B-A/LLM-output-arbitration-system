from app.graph.nodes import create_short_circuit_verdict


state = {}

result = create_short_circuit_verdict(state)

verdict = result["final_verdict"]

print("\n--- SHORT-CIRCUIT VERDICT TEST ---")
print("Quality Score:", verdict["overall_quality_score"])
print("Confidence:", verdict["confidence"])
print("Confirmed Issues:", verdict["confirmed_issues"])
print("Dismissed Flags:", verdict["dismissed_flags"])
print("Summary:", verdict["summary"])

assert verdict["overall_quality_score"] == 10
assert verdict["confidence"] == 0.99
assert verdict["confirmed_issues"] == []
assert verdict["dismissed_flags"] == []

print("Short-circuit verdict: OK")