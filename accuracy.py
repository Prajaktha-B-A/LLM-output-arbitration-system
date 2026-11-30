from openai import OpenAI
from app.schemas.critic import CriticReport


class AccuracyCritic:
    def __init__(self, client: OpenAI):
        self.client = client

    def evaluate(self, question: str, response: str) -> CriticReport:
        prompt = f"""
You are a Factual Accuracy Critic.

Your ONLY responsibility is to evaluate whether the response is factually accurate.

Do not judge:
- writing style
- completeness
- whether the response is well organized
- logical reasoning unless it creates a factual error

Question:
{question}

Response:
{response}

Evaluate the response carefully.

For every factual problem you identify:
1. Quote the relevant text.
2. Explain why it is factually incorrect or questionable.
3. Assign a severity: low, medium, or high.

Give the response a score from 1 to 5:
1 = severely inaccurate
2 = mostly inaccurate
3 = mixed accuracy
4 = mostly accurate
5 = fully accurate

Also provide your confidence from 0 to 1.
"""

        result = self.client.responses.parse(
            model="gpt-4o",
            input=prompt,
            text_format=CriticReport,
        )

        return result.output_parsed