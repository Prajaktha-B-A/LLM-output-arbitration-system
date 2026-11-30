from pydantic import BaseModel, Field
from typing import Literal


class ConfirmedIssue(BaseModel):
    quote: str = Field(
        description="Exact text from the response supporting the confirmed issue."
    )

    description: str = Field(
        description="Explanation of why the issue is confirmed."
    )

    severity: Literal["low", "medium", "high"] = Field(
        description="Severity of the confirmed issue."
    )

    evidence: str = Field(
        description="Evidence or reasoning used to confirm the issue."
    )


class DismissedFlag(BaseModel):
    quote: str = Field(
        description="Text associated with the issue raised by a critic."
    )

    reason: str = Field(
        description="Why the adjudicator dismissed the critic's flag."
    )


class FinalVerdict(BaseModel):
    overall_quality_score: int = Field(
        ge=1,
        le=10,
        description="Overall response quality score from 1 to 10."
    )

    confidence: float = Field(
        ge=0.0,
        le=1.0,
        description="Adjudicator confidence from 0 to 1."
    )

    confirmed_issues: list[ConfirmedIssue] = Field(
        default_factory=list,
        description="Issues confirmed by the adjudicator."
    )

    dismissed_flags: list[DismissedFlag] = Field(
        default_factory=list,
        description="Critic issues dismissed by the adjudicator."
    )

    summary: str = Field(
        description="One-paragraph summary of the final evaluation."
    )