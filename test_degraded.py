from app.graph.nodes import mark_degraded_if_needed


normal_state = {
    "critic_reports": [1, 2, 3],
}

degraded_state = {
    "critic_reports": [1, 2],
}


normal_result = mark_degraded_if_needed(normal_state)
degraded_result = mark_degraded_if_needed(degraded_state)


print("\n--- DEGRADED STATE TEST ---")
print("Normal state:", normal_result)
print("Degraded state:", degraded_result)

assert normal_result["degraded"] is False
assert degraded_result["degraded"] is True

print("Degraded state detection: OK")