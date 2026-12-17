
import re


# PowerShell commands permitted in our initial version.
ALLOWED_COMMANDS = {
    "get-process",
    "get-service",
    "get-psdrive",
    "get-ciminstance",
    "get-childitem",
    "get-content",
    "get-winevent",
}

def normalize_command(command: str) -> str:
    """
    Remove unnecessary whitespace from the beginning
    and end of a command.
    """

    return command.strip()



def extract_command_name(command: str) -> str | None:
    """
    Extract the first powershell command Name

    Example:
        "Get-Process -Name chrome" -> "get-process"
    """

    command = normalize_command(command)

    match = re.match(
        r"^([A-Za-z][A-Za-z0-9-]*)\b",
        command
    )
    if not match: 
        return None
    
    return match.group(1).lower()




def is_allowed_command(command : str) -> bool:
    """
    Check whether the extracted command name
    belongs to our permitted command list.
    """

    command_name = extract_command_name(command)

    if command_name is None:
        return False

    return command_name in ALLOWED_COMMANDS