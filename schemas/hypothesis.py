
from typing import Literal

from pydantic import BaseModel, Field


class Hypothesis(BaseModel):

    hypothesis_id: str = Field(
        ...,
        description="Unique identifier for the hypothesis."
    )

    statement: str = Field(
        ...,
        min_length=5,
        description="The possible explanation for the investigated problem."
    )

    supporting_evidence: list[str] = Field(
        default_factory=list,
        description="Evidence IDs that support this hypothesis."
    )

    contradicting_evidence: list[str] = Field(
        default_factory=list,
        description="Evidence IDs that contradict this hypothesis."
    )

    confidence: float = Field(
        default=0.0,
        ge=0.0,
        le=1.0,
        description="Confidence assessment between 0 and 1."
    )

    status: Literal[
        "untested",
        "testing",
        "supported",
        "contradicted",
        "inconclusive"
    ] = Field(
        default="untested",
        description="Current investigation status of the hypothesis."
    )
