from app.graph.nodes import check_perfect_agreement
from app.schemas.critic import CriticReport


reports = [
    CriticReport(
        dimension="factual_accuracy",
        score=5,
        issues=[],
        overall_confidence=0.98,
    ),
    CriticReport(
        dimension="logical_consistency",
        score=5,
        issues=[],
        overall_confidence=0.97,
    ),
    CriticReport(
        dimension="completeness",
        score=5,
        issues=[],
        overall_confidence=0.96,
    ),
]


state = {
    "critic_reports": reports,
}

result = check_perfect_agreement(state)

print("\n--- SHORT-CIRCUIT NODE TEST ---")
print("Short-circuit:", result["short_circuit"])

assert result["short_circuit"] is True

print("Short-circuit node: OK")