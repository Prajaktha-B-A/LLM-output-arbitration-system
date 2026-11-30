from app.schemas.verdict import (
    FinalVerdict,
    ConfirmedIssue,
    DismissedFlag,
)


verdict = FinalVerdict(
    overall_quality_score=8,
    confidence=0.9,
    confirmed_issues=[
        ConfirmedIssue(
            quote="The example statement.",
            description="The statement contains a logical gap.",
            severity="medium",
            evidence="The conclusion does not follow from the stated premise.",
        )
    ],
    dismissed_flags=[
        DismissedFlag(
            quote="Another statement.",
            reason="The critic's concern was not supported after review.",
        )
    ],
    summary="The response is generally strong but contains one logical issue.",
)


print("\n--- FINAL VERDICT SCHEMA TEST ---")
print("Quality Score:", verdict.overall_quality_score)
print("Confidence:", verdict.confidence)
print("Confirmed Issues:", verdict.confirmed_issues)
print("Dismissed Flags:", verdict.dismissed_flags)
print("Summary:", verdict.summary)
print("Verdict schema validation: OK")