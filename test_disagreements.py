from app.graph.nodes import detect_disagreements
from app.schemas.critic import CriticReport, Issue


reports = [
    CriticReport(
        dimension="factual_accuracy",
        score=5,
        issues=[],
        overall_confidence=0.95,
    ),
    CriticReport(
        dimension="logical_consistency",
        score=2,
        issues=[
            Issue(
                quote="Therefore, this must always be true.",
                description="The conclusion does not logically follow.",
                severity="high",
            )
        ],
        overall_confidence=0.85,
    ),
    CriticReport(
        dimension="completeness",
        score=4,
        issues=[],
        overall_confidence=0.90,
    ),
]


state = {
    "critic_reports": reports,
}

result = detect_disagreements(state)

print("\n--- DISAGREEMENT DETECTOR TEST ---")
print("Disagreements:", result["disagreements"])

if not result["disagreements"]:
    print("Disagreement detection: OK")
else:
    print("Disagreement detection: Unexpected disagreement detected.")