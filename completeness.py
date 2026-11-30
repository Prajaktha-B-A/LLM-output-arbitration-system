from ollama import Client
from app.schemas.critic import CriticReport


class CompletenessCritic:
    def __init__(self, client: Client):
        self.client = client

    def evaluate(self, question: str, response: str) -> CriticReport:
        prompt = f"""
You are a Completeness Critic.

Your ONLY responsibility is to evaluate whether the response fully
addresses the user's question.

Do not judge:
- Factual accuracy
- Logical reasoning
- Writing style
- Grammar

Question:
{question}

Response:
{response}

EVALUATION INSTRUCTIONS:

1. Identify every important part of the question.
2. Check whether the response addresses each part.
3. Identify only genuinely missing or insufficient information.
4. Do not demand unnecessary additional details.
5. Do not treat a short but complete answer as incomplete.
6. Do not mark correct information as an issue.
7. Do not confuse factual errors with missing information.
8. Consider the context and expected level of detail.

ISSUE REPORTING RULES:

For every identified completeness issue:

- The quote MUST be an exact, continuous excerpt copied from
  the original response.
- Never invent, rewrite, or paraphrase a quotation.
- Never use a question or missing information as the quotation.
- Explain clearly what information is missing.
- Assign severity as low, medium, or high.
- If no suitable exact quotation exists, do not invent one.
  Do not create an unsupported issue.

SCORING:

1 = Severely incomplete.
2 = Mostly incomplete.
3 = Partially complete.
4 = Mostly complete.
5 = Fully complete.

CONFIDENCE:

Provide a confidence value between 0.0 and 1.0.
Reduce confidence when the question is ambiguous or the
expected level of detail is unclear.

IMPORTANT:

Evaluate completeness only.
Do not penalize the response for information that the question
does not require.
A response can be factually correct and still be incomplete.
A response can also be short and fully complete.

Return only a valid structured CriticReport.
"""

        result = self.client.chat(
            model="llama3.2",
            messages=[
                {
                    "role": "user",
                    "content": prompt,
                }
            ],
            format=CriticReport.model_json_schema(),
        )

        report = CriticReport.model_validate_json(
            result["message"]["content"]
        )

        valid_issues = []

        for issue in report.issues:
            quote = issue.quote.strip()

            if quote and quote in response:
                valid_issues.append(issue)

        return report.model_copy(
            update={
                "issues": valid_issues
            }
        )