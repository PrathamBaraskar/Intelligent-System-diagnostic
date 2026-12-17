import re # it helps match text 

from schemas.command import CommandRequest
from utils.command_utils import extract_command_name, is_allowed_command, normalize_command



APPROVAL_REQUIRED_COMMANDS = {
    "get-childitem",
    "get-content",
    "get-winevent",
}

SAFE_CHARACTERS = re.compile(   
    r"^[A-Za-z0-9_\s\\/:.*?=-]+$"
)



MAX_COMMAND_LENGTH = 1000

def validate_command(command_request : CommandRequest) -> dict:
    """
    Independantly validate a proposed Powershell command.

    Returns a decision indicating whether a ccommand is permitted, requires a user approval,
    or must be rejected.

    This is a conservative first-layer validator, not a complete powershell security sandbox.

    """

    command = normalize_command(command_request.command)

    # reject empty command
    if not command:
        return {
            "allowed" : False,
            "requires_approval" : False, 
            "reason" : "Command cannot be Empty"
        }
    # limit command length
    if len(command) > MAX_COMMAND_LENGTH:
        return {
            "allowed": False,
            "requires_approval": False,
            "reason": "Command exceeds the maximum allowed length."
        }
    #reject multiple command and script expressions.

    if not SAFE_CHARACTERS.fullmatch(command):
        return {
            "allowed": False,
            "requires_approval": False,
            "reason": "Command contains unsupported or potentially unsafe characters."
        }

    command_name = extract_command_name(command)

    if command_name is None:
        return {
            "allowed": False,
            "requires_approval": False,
            "reason": "Unable to identify a valid PowerShell command."
        }        

    

    # checck the command allow list 

    if not is_allowed_command(command):
        return {
            "allowed": False,
            "requires_approval": False,
            "reason": f"Command '{command_name}' is not permitted."
        }


    # Restrict CIM Queries to seleccted system information classes.

    if command_name == "get-ciminstance":
        allowed_classes = {
            "win32_operatingsystem",
            "win32_processor",
            "win32_computersystem",
            "win32_logicaldisk",
        }      

        arguments = command.lower().split()

        if not any(
            item in allowed_classes for item in arguments
        ):
                return {
                    "allowed": False,
                    "requires_approval": False,
                    "reason": "This CIM class is not permitted."
                }

    # Dtermine approval 

    requires_approval = (
         command_name in APPROVAL_REQUIRED_COMMANDS
    )

    return {
        "allowed": True,
        "requires_approval": requires_approval,
        "reason": (
            "User approval is required for this operation."
            if requires_approval
            else "Command passed the initial safety checks."
        )
    }



