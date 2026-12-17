
from schemas.command import CommandExecutionResult
from schemas.evidence import EvidenceRecord
from utils.id_generator import generate_id


def organize_command_result(
    command_result: CommandExecutionResult,
) -> EvidenceRecord | None:

    """
    Convert a PowerShell execution result
    into a structured Evidence Record.
    """

    # Step 1: Skip commands that were not executed
    if command_result.status in {
        "rejected",
        "approval_required",
    }:
        return None

    # Step 2: Collect normal output and error output
    stdout = command_result.stdout.strip()
    stderr = command_result.stderr.strip()

    content_parts = []

    if stdout:
        content_parts.append(
            f"Command Output:\n{stdout}"
        )

    if stderr:
        content_parts.append(
            f"Command Error:\n{stderr}"
        )

    # Step 3: Do not create empty evidence
    if not content_parts:
        return None

    # Step 4: Combine output into one content string
    content = "\n\n".join(content_parts)

    # Step 5: Preserve execution metadata
    content += (
        f"\n\nExecution Status: {command_result.status}"
        f"\nReturn Code: {command_result.return_code}"
    )

    if command_result.timed_out:
        content += "\nCommand timed out."

    if command_result.truncated:
        content += "\nOutput was truncated."

    # Step 6: Generate a unique evidence ID
    evidence_id = generate_id("EV")

    # Step 7: Create the Evidence Record
    evidence = EvidenceRecord(
        evidence_id=evidence_id,
        source=f"PowerShell: {command_result.command}",
        content=content,
        evidence_type="system_diagnostic",
        command_id=command_result.command_id,
        relevance=command_result.purpose,
    )

    return evidence
