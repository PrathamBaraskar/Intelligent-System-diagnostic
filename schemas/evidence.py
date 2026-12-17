from pydantic import BaseModel, Field

class EvidenceRecord(BaseModel):

    evidence_id : str = Field(
        ...,
        description = "Unique identifier for this evidence"
    )

    source: str = Field(
        ...,
        description= "Where the evidence came from"
    )

    content : str = Field(
        ...,
        min_length= 1,
        description= "Actual Evidence content"
    )

    evidence_type: str = Field(
        ...,
        description="Type of evidence, such as log, text, or CSV."
    )

    command_id: str | None = Field(
        default=None,
        description="ID of the PowerShell command that generated this evidence, if applicable."
    )

    relevance: str | None = Field(
        default=None,
        description="Why this evidence may be relevant to the investigation."
    )    