from anthropic import Anthropic
from app.schemas.critic import CriticReport


class LogicCritic:
    def __init__(self, client: Anthropic):
        self.client = client

    def evaluate(self, question: str, response: str) -> CriticReport:
        prompt = f"""
You are a Logical Consistency Critic.

Your ONLY responsibility is to evaluate the logical reasoning and consistency
of the response.

Do not judge:
- factual accuracy unless a factual error directly affects the reasoning
- completeness
- writing style

Question:
{question}

Response:
{response}

Evaluate the reasoning carefully.

Look for:
- contradictions
- unsupported conclusions
- invalid reasoning
- logical gaps
- cause-and-effect errors
- conclusions that do not follow from the given information

For every logical problem you identify:
1. Quote the relevant text.
2. Explain why the reasoning is problematic.
3. Assign a severity: low, medium, or high.

Give the response a score from 1 to 5:
1 = severely illogical
2 = mostly illogical
3 = mixed logical quality
4 = mostly logically sound
5 = fully logically sound

Also provide your confidence from 0 to 1.

Return the result using the required structured format.
"""

        result = self.client.messages.create(
            model="claude-3-5-sonnet-latest",
            max_tokens=2000,
            tools=[
                {
                    "name": "submit_critic_report",
                    "description": "Submit the logical consistency evaluation.",
                    "input_schema": CriticReport.model_json_schema(),
                }
            ],
            tool_choice={
                "type": "tool",
                "name": "submit_critic_report",
            },
            messages=[
                {
                    "role": "user",
                    "content": prompt,
                }
            ],
        )

        for block in result.content:
            if block.type == "tool_use":
                return CriticReport.model_validate(block.input)

        raise ValueError("Claude did not return a structured critic report.")