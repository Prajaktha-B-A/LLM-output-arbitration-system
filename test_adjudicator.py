from app.graph.adjudicator import (
    prepare_adjudication,
    build_adjudication_prompt,
)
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
    "question": "Why is exercise important?",
    "response": "Exercise improves health, so everyone who exercises will never get sick.",
    "critic_reports": reports,
    "disagreements": [
        "Critic scores differ by more than 2 points."
    ],
}


result = prepare_adjudication(state)

print("\n--- ADJUDICATOR INPUT TEST ---")
print("Question:", result["question"])
print("Response:", result["response"])
print("Number of critic reports:", len(result["critic_reports"]))
print("Disagreements:", result["disagreements"])
print("Adjudicator input preparation: OK")

prompt = build_adjudication_prompt(state)

print("\n--- ADJUDICATION PROMPT TEST ---")
print(prompt)
print("\nAdjudication prompt generation: OK")

from app.graph.adjudicator import run_adjudicator


verdict_state = run_adjudicator(state)

verdict = verdict_state["final_verdict"]

print("\n--- FINAL ADJUDICATOR RESULT ---")
print("Quality Score:", verdict.overall_quality_score)
print("Confidence:", verdict.confidence)
print("Confirmed Issues:", verdict.confirmed_issues)
print("Dismissed Flags:", verdict.dismissed_flags)
print("Summary:", verdict.summary)

print("\nAdjudicator execution: OK")
degraded_test_state = dict(state)
degraded_test_state["degraded"] = True

degraded_prompt = build_adjudication_prompt(
    degraded_test_state
)

print("\n--- DEGRADED ADJUDICATION PROMPT TEST ---")

if "ARBITRATION MODE:" in degraded_prompt:
    print("Arbitration mode section: OK")
else:
    raise AssertionError(
        "Arbitration mode section was not found."
    )

if "DEGRADED" in degraded_prompt:
    print("Degraded mode detected: OK")
else:
    raise AssertionError(
        "DEGRADED mode was not included in the prompt."
    )

print("Degraded adjudication prompt: OK")