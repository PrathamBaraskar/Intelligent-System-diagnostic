from pydantic import BaseModel, Field


class HypothesisProposal(BaseModel):
    """
    A hypothesis proposed by the Investigation Agent.

    Python will assign the unique hypothesis ID later.
    """

    statement: str = Field(
        ...,
        min_length=5,
        description="A possible explanation for the investigated problem."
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
        ...,
        ge=0.0,
        le=1.0,
        description="Estimated confidence between 0 and 1."
    )



class InvestigationAnalysis(BaseModel):
    """
    Complete analysis produced by the Investigation Agent.
    """

    summary: str = Field(
        ...,
        min_length=10,
        description="Summary of what the available evidence indicates."
    )

    hypotheses: list[HypothesisProposal] = Field(
        default_factory=list,
        description="Possible explanations supported by the evidence."
    )

    findings: list[str] = Field(
        default_factory=list,
        description="Important observations from the evidence."
    )

    missing_information: list[str] = Field(
        default_factory=list,
        description="Information needed to investigate further."
    )

    recommended_next_steps: list[str] = Field(
        default_factory=list,
        description="Suggested next diagnostic actions."
    )

    needs_more_investigation: bool = Field(
        ...,
        description="Whether more evidence is needed before concluding."
    )