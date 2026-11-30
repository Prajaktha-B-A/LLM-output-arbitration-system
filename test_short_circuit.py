from app.schemas.critic import CriticReport


def should_short_circuit(reports):
    if len(reports) != 3:
        return False

    return all(
        report.score == 5 and not report.issues
        for report in reports
    )


perfect_reports = [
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


result = should_short_circuit(perfect_reports)

print("\n--- PERFECT AGREEMENT TEST ---")
print("Short-circuit:", result)

assert result is True

print("Perfect-agreement detection: OK")