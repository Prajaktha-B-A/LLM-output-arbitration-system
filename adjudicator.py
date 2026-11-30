from ollama import Client

from app.graph.state import ArbitrationState
from app.schemas.verdict import FinalVerdict


def prepare_adjudication(state: ArbitrationState) -> dict:

    question = state.get("question", "").strip()
    response = state.get("response", "").strip()
    reports = state.get("critic_reports", [])
    disagreements = state.get("disagreements", [])

    if not question:
        raise ValueError("Question is required for adjudication.")

    if not response:
        raise ValueError("Response is required for adjudication.")

    if len(reports) < 2:
        raise ValueError(
            f"Expected 2 critic reports, but received {len(reports)}."
        )

    return {
        "question": question,
        "response": response,
        "critic_reports": reports,
        "disagreements": disagreements,
    }


def build_adjudication_prompt(state: ArbitrationState) -> str:

    question = state["question"]
    response = state["response"]
    reports = state["critic_reports"]
    disagreements = state.get("disagreements", [])
    degraded = state.get("degraded", False)
    arbitration_mode = "DEGRADED" if degraded else "FULL"

    reports_text = ""

    for report in reports:

        reports_text += (
            f"\nDimension: {report.dimension}"
            f"\nScore: {report.score}/5"
            f"\nConfidence: {report.overall_confidence}"
        )

        for issue in report.issues:
            reports_text += (
                f"\nIssue quote: {issue.quote}"
                f"\nDescription: {issue.description}"
                f"\nSeverity: {issue.severity}\n"
            )

    disagreements_text = "\n".join(disagreements)

    prompt = f"""
You are an independent adjudicator in an LLM Output Arbitration System.

Original Question:
{question}

AI Generated Response:
{response}

Critic Reports:
{reports_text}

Disagreements:
{disagreements_text}

ARBITRATION MODE:
{arbitration_mode}

Degraded Evaluation:
{degraded}

EVALUATION RULES:

1. Examine each critic issue independently.
2. Never accept a critic's claim automatically.
3. Verify every quotation against the original response.
4. Only use exact quotations from the original response.
5. Never invent evidence.
6. Do not mark correct statements as incorrect.
7. Do not confuse missing details with factual errors.
8. Distinguish logical contradictions from reasonable statements.
9. Dismiss unsupported critic flags with an explanation.
10. Confirm only issues supported by the supplied information.
11. Do not claim independent external fact verification.

QUALITY SCORE:
1-2: Very poor.
3-4: Major problems.
5-6: Partially correct.
7-8: Good with minor limitations.
9-10: Excellent.

CONFIDENCE:
Use a number between 0.0 and 1.0.
Reduce confidence when evidence is weak or critics disagree.
Reduce confidence in degraded evaluation.

OUTPUT:
Return a structured FinalVerdict with:
- overall_quality_score: integer from 1 to 10
- confidence: number from 0.0 to 1.0
- confirmed_issues
- dismissed_flags
- summary

Each confirmed issue must contain:
- quote
- description
- severity
- evidence

Each dismissed flag must contain:
- quote
- reason

Return only the structured verdict.
"""

    return prompt


def run_adjudicator(state: ArbitrationState) -> dict:

    prompt = build_adjudication_prompt(state)

    client = Client()

    result = client.chat(
        model="llama3.2",
        messages=[
            {
                "role": "user",
                "content": prompt,
            }
        ],
        format=FinalVerdict.model_json_schema(),
    )

    verdict = FinalVerdict.model_validate_json(
        result["message"]["content"]
    )

    original_response = state["response"]

    # Normalize quotations for consistent comparison.
    def normalize_quote(quote: str) -> str:
        return " ".join(quote.strip().lower().split())

    # Collect quotations dismissed by the adjudicator.
    dismissed_quotes = {
        normalize_quote(flag.quote)
        for flag in verdict.dismissed_flags
        if flag.quote.strip()
    }

    # Keep only valid confirmed issues.
    valid_issues = []

    for issue in verdict.confirmed_issues:

        normalized_quote = normalize_quote(issue.quote)

        if (
            issue.quote.strip()
            and issue.quote in original_response
            and normalized_quote not in dismissed_quotes
        ):
            valid_issues.append(issue)

    # Reduce confidence when external critics were unavailable.
    final_confidence = verdict.confidence

    if state.get("degraded", False):
        final_confidence = min(final_confidence, 0.65)

    # Update the final verdict.
    # Generate a summary consistent with the final issue lists.

    if valid_issues:
        final_summary = (
            f"The adjudicator confirmed {len(valid_issues)} issue(s) "
            "in the AI-generated response. "
    )
    elif verdict.dismissed_flags:
        final_summary = (
            "The adjudicator did not confirm any issues. "
            f"{len(verdict.dismissed_flags)} critic flag(s) "
            "were dismissed after evaluation. "
        )
    else:
        final_summary = (
            "The adjudicator did not confirm any issues in the "
            "AI-generated response based on the available critic reports. "
        )

    if state.get("degraded", False):
        final_summary += (
            "Confidence is reduced because the evaluation used "
            "fallback execution."
        )

    verdict = verdict.model_copy(
        update={
            "confirmed_issues": valid_issues,
            "confidence": final_confidence,
            "summary": final_summary,
        }
    )

    return {
        "final_verdict": verdict
    }