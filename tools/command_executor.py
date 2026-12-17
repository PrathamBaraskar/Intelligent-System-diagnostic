import subprocess # it is a python module Used to run external tools and interact with Powershell or CMD 

from schemas.command import CommandRequest
from tools.command_validator import validate_command

# Maximum time a command is allowed to run

COMMAND_TIMEOUT = 15 

# Maximum amount of output we for the investigation

MAX_OUTPUT_CHARS = 10_000

def execute_command(command_request: CommandRequest, user_approved: bool = False) -> dict:
    """
    Validate and execute an approved Powershell Command.

    Commands run without administrator privilages.
    
    """

    # Validate the command again before execution 

    validation = validate_command(command_request)

    if not validation['allowed']:
        return {
            "status": "rejected",
            "stdout": "",
            "stderr": validation["reason"],
            "return_code": None,
            "timed_out": False,
            "truncated": False,
        }

    if validation['requires_approval'] and not user_approved:
        return {
            "status": "approval_required",
            "stdout": "",
            "stderr": validation["reason"],
            "return_code": None,
            "timed_out": False,
            "truncated": False,
        }

    #prepare the powershell command 

    powershell_command = [
        'powershell.exe',  #program python should run
        '-NoProfile', # Dont load the user profile
        '-NonInteractive', # Run without interactive prompts
        '-Command', # Tell powershell that the following argument is a command to provess
        command_request.command
    ]

    try:
        # execute powershell without using the system shell 
        result = subprocess.run(
            powershell_command,
            capture_output = True,
            text = True, 
            encoding = "utf-8",
            errors = "replace",
            timeout = COMMAND_TIMEOUT,
            shell = False,
            check = False
        )

        # capture the output stdout = Standard output , while stderr = standard error

        stdout = result.stdout or ""
        stderr = result.stderr or ""

        # limit the output 

        truncated = (   #used to checck in the return whether the output was shortened it will return "True" if it was truncated and "False" if it wasnt 
            len(stdout) > MAX_OUTPUT_CHARS 
            or len(stderr) > MAX_OUTPUT_CHARS
        )

        stdout = stdout[:MAX_OUTPUT_CHARS]
        stderr = stderr[:MAX_OUTPUT_CHARS]

        return {
            "status" : (
                "success" if result.returncode == 0 else "failed"
            ),
            "stdout" : stdout,
            "stderr" : stderr,
            "return_code" : result.returncode,
            "timed_out" : False,
            "truncated" : truncated
        }
    except FileNotFoundError:
        return {
            "status": "error",
            "stdout": "",
            "stderr": "PowerShell executable was not found.",
            "return_code": None,
            "timed_out": False,
            "truncated": False,
        }

    except OSError as error:
        return {
            "status": "error",
            "stdout": "",
            "stderr": str(error),
            "return_code": None,
            "timed_out": False,
            "truncated": False,
        }

    except subprocess.TimeoutExpired:
        return {
            "status": "timeout",
            "stdout": "",
            "stderr": f"Command exceeded the {COMMAND_TIMEOUT}-second timeout.",
            "return_code": None,
            "timed_out": True,
            "truncated": False,
        }


