from typing import Annotated, TypedDict
import operator

from app.schemas.critic import CriticReport
from app.schemas.verdict import FinalVerdict


class ArbitrationState(TypedDict, total=False):
    question: str
    response: str

    critic_reports: Annotated[
        list[CriticReport],
        operator.add,
    ]
    critique_collection_complete: bool

    disagreements: list[str]
    degraded: Annotated[bool, operator.or_]
    short_circuit: bool
    final_verdict: FinalVerdict
