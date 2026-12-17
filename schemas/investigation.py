from pydantic import BaseModel, Field


class InvestigationRequest(BaseModel):

    question: str = Field(
        ..., # three dots means this field is required.
        min_length = 5, # atleast 5 characters shouuld be there
        description= "The problem the user wants to investigate."
    )

    context: str | None = Field(   #context: str | None means that the context can either be string or none means that 
        # if a user ask a query without additional context we will still allow it.
        default = None
        description="Additional information provided by the user."

    )

    evidence_files: list[str] = Field(
        default_factory= list   # creates a new list whenever no evidence files are provided it ensures each request gets new list for each request.
        description="Paths or identifiers of uploaded evidence files."

    )

    

