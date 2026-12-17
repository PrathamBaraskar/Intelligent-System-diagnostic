
from langchain_core.messages import HumanMessage, SystemMessage

from schemas.command import (
    CommandPlan,
    CommandRequest,
    CommandExecutionResult,
)

from services.llm_service import get_llm
from prompts.command_generation_prompt import COMMAND_GENERATION_PROMPT

from utils.id_generator import generate_id
from tools.command_validator import validate_command


# Limits the historical information sent to Groq.
MAX_PREVIOUS_RESULTS = 5
MAX_RESULT_CHARS = 500


def summarize_previous_results(
    previous_results: list[CommandExecutionResult] | None = None,
) -> str:

    if not previous_results:
        return "No previous investigation results."

    # Only use the most recent results.
    recent_results = previous_results[-MAX_PREVIOUS_RESULTS:]

    summaries = []

    for result in recent_results:

        # Extract useful information instead of sending
        # the complete Python object representation.
        summary = (
            f"Command: {result.command}\n"
            f"Status: {result.status}\n"
            f"Purpose: {result.purpose}\n"
            f"Output: {result.stdout[:MAX_RESULT_CHARS]}\n"
            f"Error: {result.stderr[:MAX_RESULT_CHARS]}\n"
        )

        if result.truncated:
            summary += "Note: Original command output was truncated.\n"

        summaries.append(summary)

    return "\n".join(summaries)


def generate_command_plan(
    question: str,
    context: str | None = None,
    previous_results: list[CommandExecutionResult] | None = None,
) -> CommandPlan:

    # Step 1: Connect to Groq.
    llm = get_llm()

    # Step 2: Require a structured Pydantic response.
    structured_llm = llm.with_structured_output(CommandPlan)

    # Step 3: Summarize previous execution results.
    previous_results_summary = summarize_previous_results(
        previous_results
    )

    # Step 4: Prepare a compact user message.
    user_message = f"""
Investigation question:
{question}

Additional context:
{context or "None provided."}

Previous investigation results:
{previous_results_summary}

Generate the next appropriate PowerShell diagnostic plan.
"""

    # Step 5: Send the request to Groq.
    response = structured_llm.invoke(
        [
            SystemMessage(content=COMMAND_GENERATION_PROMPT),
            HumanMessage(content=user_message),
        ]
    )

    return response


def create_command_requests(plan: CommandPlan) -> list[CommandRequest]:

    command_requests = []

    for proposal in plan.commands:

        # Step 1: Generate a unique command ID.
        command_request = CommandRequest(
            command_id=generate_id("CMD"),
            command=proposal.command,
            purpose=proposal.purpose,
            risk_level=proposal.risk_level,
            requires_approval=False,
        )

        # Step 2: Validate the proposed command.
        validation = validate_command(command_request)

        # Step 3: Reject commands that fail validation.
        if not validation["allowed"]:
            print(
                f"Rejected: {proposal.command} "
                f"| Reason: {validation['reason']}"
            )
            continue

        # Step 4: Update the approval requirement
        # using the validator's decision.
        command_request = command_request.model_copy(
            update={
                "requires_approval": validation["requires_approval"]
            }
        )

        # Step 5: Store the validated command.
        command_requests.append(command_request)

    return command_requests
