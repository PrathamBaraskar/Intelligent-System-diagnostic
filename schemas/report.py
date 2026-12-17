
from pydantic import BaseModel, Field


class InvestigationReport(BaseModel):

    investigation_id: str = Field(
        ...,
        description="Unique identifier for this investigation."
    )

    question: str = Field(
        ...,
        description="Original investigation question."
    )

    summary: str = Field(
        ...,
        description="Brief summary of the investigation."
    )

    commands_executed: list[str] = Field(
        default_factory=list,
        description="PowerShell commands actually executed during the investigation."
    )

    evidence: list[str] = Field(
        default_factory=list,
        description="Evidence IDs used during the investigation."
    )

    hypotheses: list[str] = Field(
        default_factory=list,
        description="Hypothesis IDs evaluated during the investigation."
    )

    findings: list[str] = Field(
        default_factory=list,
        description="Important findings discovered during the investigation."
    )

    limitations: list[str] = Field(
        default_factory=list,
        description="Missing information or limitations affecting the investigation."
    )

    recommendations: list[str] = Field(
        default_factory=list,
        description="Suggested next steps based on the findings."
    )
