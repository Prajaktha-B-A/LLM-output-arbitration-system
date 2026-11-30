from app.schemas.critic import CriticReport, Issue


report = CriticReport(
    dimension="logical_consistency",
    score=4,
    issues=[
        Issue(
            quote="The example statement",
            description="The reasoning contains a small logical gap.",
            severity="low",
        )
    ],
    overall_confidence=0.9,
)


print("\n--- CRITIC REPORT SCHEMA TEST ---")
print("Dimension:", report.dimension)
print("Score:", report.score)
print("Confidence:", report.overall_confidence)
print("Issues:", report.issues)
print("Schema validation: OK")