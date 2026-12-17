
import operator

from typing import Annotated, TypedDict

from schemas.command import CommandRequest, CommandExecutionResult
from schemas.evidence import EvidenceRecord
from schemas.hypothesis import Hypothesis
from schemas.report import InvestigationReport


class InvestigationState(TypedDict):

    # Investigation identification
    investigation_id: str

    # Original user request
    question: str
    context: str | None
    evidence_files: list[str]

    # Cumulative command history 
    commands: Annotated[list[CommandRequest], operator.add]
    command_results: Annotated[
    list[CommandExecutionResult],
    operator.add
]

    #current investigation cycle 
    pending_commands: list[CommandRequest]
    new_command_results: list[CommandExecutionResult]

    # Investigation data
    evidence: Annotated[list[EvidenceRecord], operator.add]
    hypotheses: Annotated[list[Hypothesis], operator.add]

    # Analysis results
    findings: Annotated[list[str], operator.add]
    limitations: Annotated[list[str], operator.add]
    recommendations: Annotated[list[str], operator.add]

    #latet analysis
    #cycle count 
    cycle_count: int 
    analysis_summary: str | None
    needs_more_investigation: bool

    

    # Final report
    report: InvestigationReport | None


