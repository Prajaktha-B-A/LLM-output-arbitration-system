from typing import Any

from openai import OpenAI
from anthropic import Anthropic
from ollama import Client

from app.graph.state import ArbitrationState
from app.utils.retry import run_with_fallback
from app.schemas.critic import CriticReport
from app.critics.accuracy import AccuracyCritic
from app.critics.logic import LogicCritic
from app.critics.completeness import CompletenessCritic


def parse_input(state: ArbitrationState) -> ArbitrationState:
    question = state.get("question", "").strip()
    response = state.get("response", "").strip()

    if not question:
        raise ValueError("Question cannot be empty.")
    if not response:
        raise ValueError("Response cannot be empty.")

    return {"question": question, "response": response}


def _evaluate_locally(
    dimension: str,
    question: str,
    response: str,
) -> CriticReport:
    instructions = {
        "factual_accuracy": """
Evaluate factual accuracy only. Identify incorrect or questionable
claims. Score 1 for very inaccurate and 5 for fully accurate.
""",
        "logical_consistency": """
Evaluate logical reasoning only. Look for contradictions, unsupported
conclusions, invalid reasoning, and logical gaps.
Score 1 for very illogical and 5 for fully logical.
""",
        "completeness": """
Evaluate whether the response fully answers the question. Identify
missing information and unanswered parts.
Score 1 for very incomplete and 5 for fully complete.
""",
    }

    prompt = f"""
You are a specialized {dimension} critic.

{instructions[dimension]}

Question:
{question}

Response:
{response}

Return a structured evaluation matching the required schema.

IMPORTANT RULES:
1. Every identified issue MUST have a non-empty quote.
2. The quote MUST be copied exactly from the original response.
3. Never invent, paraphrase, or leave the quote blank.
4. The quote must be an actual substring of the original response.
5. If no issue is found, return an empty issues list.
6. Include a clear description and severity: low, medium, or high.
7. Set confidence between 0 and 1.

Return only the structured evaluation.
"""

    client = Client()

    for attempt in range(2):
        result = client.chat(
            model="llama3.2",
            messages=[{"role": "user", "content": prompt}],
            format=CriticReport.model_json_schema(),
        )

        report = CriticReport.model_validate_json(
            result["message"]["content"]
        )

        invalid_quotes = [
            issue.quote
            for issue in report.issues
            if not issue.quote.strip()
            or issue.quote.strip().casefold()
            not in response.casefold()
        ]

        if not invalid_quotes:
            if report.dimension != dimension:
                report = report.model_copy(
                    update={"dimension": dimension}
                )

            return report

        if attempt == 0:
            prompt += f"""

CORRECTION REQUIRED:

Your previous report contained an empty or incorrect quote.

Invalid quotes:
{invalid_quotes}

Regenerate the complete evaluation.
Every issue quote must be a non-empty, exact substring
copied from the original response.
Do not return an empty quote.
"""

    raise ValueError(
        f"{dimension} critic could not produce valid exact quotes."
    )


def _run_critic_with_fallback(
    name: str,
    dimension: str,
    evaluate: Any,
    state: ArbitrationState,
) -> ArbitrationState:
    used_fallback = False

    def fallback(error: Exception):
        nonlocal used_fallback
        used_fallback = True

        print(f"{name} unavailable: {error}")
        print(f"{name}: trying local Ollama fallback.")

        try:
            report = _evaluate_locally(
                dimension,
                state["question"],
                state["response"],
            )
            print(f"{name}: local fallback succeeded.")
            return report
        except Exception as fallback_error:
            print(f"{name}: local fallback failed: {fallback_error}")
            return None

    report = run_with_fallback(
        evaluate,
        fallback,
        retries=2,
    )

    if report is None:
        return {"degraded": True}

    if used_fallback:
        report = report.model_copy(
            update={
                "overall_confidence": min(
                    report.overall_confidence, 0.65
                )
            }
        )

    return {
        "critic_reports": [report],
        "degraded": used_fallback,
    }


def run_accuracy_critic(state: ArbitrationState) -> ArbitrationState:
    def evaluate() -> CriticReport:
        client = OpenAI()
        critic = AccuracyCritic(client)
        return critic.evaluate(state["question"], state["response"])

    return _run_critic_with_fallback(
        "Accuracy critic",
        "factual_accuracy",
        evaluate,
        state,
    )


def run_logic_critic(state: ArbitrationState) -> ArbitrationState:
    def evaluate() -> CriticReport:
        client = Anthropic()
        critic = LogicCritic(client)
        return critic.evaluate(state["question"], state["response"])

    return _run_critic_with_fallback(
        "Logic critic",
        "logical_consistency",
        evaluate,
        state,
    )


def run_completeness_critic(
    state: ArbitrationState,
) -> ArbitrationState:
    def evaluate() -> CriticReport:
        client = Client()
        critic = CompletenessCritic(client)
        return critic.evaluate(state["question"], state["response"])

    return _run_critic_with_fallback(
        "Completeness critic",
        "completeness",
        evaluate,
        state,
    )


def collect_critiques(state: ArbitrationState) -> ArbitrationState:
    reports = state.get("critic_reports", [])

    if len(reports) < 2:
        raise ValueError(
            f"At least 2 critic reports are required, but received {len(reports)}."
        )

    return {"critique_collection_complete": True}


def detect_disagreements(state: ArbitrationState) -> ArbitrationState:
    reports = state.get("critic_reports", [])

    if len(reports) < 2:
        raise ValueError(
            "At least 2 critic reports are required for disagreement detection."
        )

    disagreements = []
    quote_assessments = {}

    for report in reports:
        for issue in report.issues:
            quote = " ".join(issue.quote.strip().casefold().split())

            if not quote:
                continue

            quote_assessments.setdefault(quote, []).append(
                {
                    "dimension": report.dimension,
                    "severity": issue.severity,
                }
            )

    for quote, assessments in quote_assessments.items():
        if len(assessments) < 2:
            continue

        severities = {
            assessment["severity"]
            for assessment in assessments
        }

        if len(severities) > 1:
            disagreements.append(
                "Critics assigned different severity levels "
                f"to the same quoted text: {quote}"
            )

    return {
        "disagreements": disagreements
    }

def mark_degraded_if_needed(
    state: ArbitrationState,
) -> ArbitrationState:
    reports = state.get("critic_reports", [])
    degraded = state.get("degraded", False) or len(reports) < 3
    return {"degraded": degraded}


def check_perfect_agreement(
    state: ArbitrationState,
) -> ArbitrationState:
    reports = state.get("critic_reports", [])

    if len(reports) != 3 or state.get("degraded", False):
        return {"short_circuit": False}

    perfect_agreement = all(
        report.score == 5 and not report.issues
        for report in reports
    )

    return {"short_circuit": perfect_agreement}


def create_short_circuit_verdict(
    state: ArbitrationState,
) -> ArbitrationState:
    return {
        "final_verdict": {
            "overall_quality_score": 10,
            "confidence": 0.99,
            "confirmed_issues": [],
            "dismissed_flags": [],
            "summary": (
                "All three critics independently rated the response "
                "as fully accurate, logically consistent, and complete. "
                "The response therefore passed with high confidence."
            ),
        }
    }