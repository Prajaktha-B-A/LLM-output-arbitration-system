from pydantic import BaseModel, Field
from typing import Literal


class Issue(BaseModel):
    quote: str = Field(description="Exact text from the response related to the issue.")
    description: str = Field(description="Explanation of why this is an issue.")
    severity: Literal["low", "medium", "high"] = Field(
        description="Severity of the identified issue."
    )


class CriticReport(BaseModel):
    dimension: Literal[
        "factual_accuracy",
        "logical_consistency",
        "completeness",
    ] = Field(description="The evaluation dimension of this critic.")

    score: int = Field(
        ge=1,
        le=5,
        description="Quality score from 1 (very poor) to 5 (excellent).",
    )

    issues: list[Issue] = Field(
        default_factory=list,
        description="Issues identified by the critic.",
    )

    overall_confidence: float = Field(
        ge=0.0,
        le=1.0,
        description="Critic's confidence in its evaluation, from 0 to 1.",
    )