from schemas.state import InvestigationState
from agents.command_planner import (
    generate_command_plan,
    create_command_requests
)

from tools.command_executor import execute_command
from schemas.command import CommandExecutionResult

from tools.evidence_organizer import organize_command_result

from agents.investigation_agent import analyze_investigation, create_hypothesis

from agents.report_agent import generate_investigation_report


def plan_commands_node(state: InvestigationState) -> dict:

    """
    Generate and validate Powershell commands
    based on the investigation question.

    """

    # Read the information from the shared state

    question = state['question']
    context = state.get('context')
    previous_results = state.get('command_results', [])

    # Ask the command planner agent to generate a plan.
    
    command_plan = generate_command_plan(
        question = question, 
        context = context,
        previous_results= previous_results
    )

    # Convert the plan into validated command request 

    command_requests = create_command_requests(command_plan)

    return {
        "commands" : command_requests,
        "pending_commands": command_requests
    }


def execute_commands_node(state: InvestigationState) -> dict:
    """
    Execute the commands stored in the investigation state.
    collect and return their execution results.
    
    """

    # Create an empty list for storing the execution result 

    new_command_results = []

    # Retrieve commands from the shared state.

    pending_commands = state.get("pending_commands",[])

    # Execute each command individually 

    for command_request in pending_commands:

        execution_result = execute_command(
            command_request=command_request,
            user_approved = False
        )

        # Combine command information with execution output.

        result_record = CommandExecutionResult(
            command_id = command_request.command_id,
            command = command_request.command,
            purpose = command_request.purpose,
            risk_level = command_request.risk_level,

            **execution_result # This just means that Like I have. Written the results of the execution result. OK. I'm just taking the execution result and unpacking it

        )

        new_command_results.append(result_record)

    return {
        "command_results" : new_command_results,
        "new_command_results": new_command_results,
        "pending_commands": []
    }



def organize_evidence_node(state: InvestigationState) -> dict:

    """
    Convert command execution results into structured evidence records
    """
    # Create an empty list for new evidence 

    evidence_records = []

    # retrieve command execution results 

    new_command_results = state.get('new_command_results', [])

    # process each result 

    for command_result in new_command_results:

        evidence = organize_command_result(
            command_result= command_result
        )

        if evidence is not None:
            evidence_records.append(evidence)

    return {
        'evidence': evidence_records
    }

def analyze_investigation_node(state: InvestigationState) -> dict:
    """
    Analyze collected evidence and generate hypothesis, findings , limitations and recommendations.
    """

    # Read the information from the shared state.

    question = state['question']
    context = state.get("context")
    evidence = state.get("evidence", [])

    # Ask the investigation agent to analyze the evidence. 

    analysis = analyze_investigation(
        question = question,
        evidence= evidence,
        context = context
    )

    hypotheses = create_hypothesis(
        analysis= analysis,
        evidence=evidence
    )

    return {
        "hypotheses": hypotheses,
        "findings" : analysis.findings,
        "limitations" : analysis.missing_information,
        "recommendations" : analysis.recommended_next_steps,
        "analysis_summary": analysis.summary,
        "needs_more_investigation": analysis.needs_more_investigation,
        "cycle_count": state.get("cycle_count", 0) + 1,


    }


def generate_report_node(state: InvestigationState) -> dict:

    """
    Generate the final Investigation report
    using the information collected in shared state
    """

    # Retrieve. Command execution result

    command_results = state.get("command_results", [])

    # identify commands that actually ran 

    commands_executed = [
        item.command
        for item in command_results
        if item.status in {'success', 'failed', 'timeout'}
    ]

    # collect evidence ids 

    evidence_ids = [
        item.evidence_id
        for item in state.get('evidence', [])
    ]

    # get hypotheses ids 
    
    hypothesis_ids = [
         item.hypothesis_id
         for item in state.get('hypotheses',[])
     ]

    # prepare the complete investigation data 

    investigation_data = {
        "investigation_id" : state["investigation_id"],
        "question" : state['question'],
        "summary" : state.get("analysis_summary") or "",
        "commands_executed" : commands_executed,
        "evidence" : evidence_ids,
        "hypotheses" : hypothesis_ids,
        "findings" : state.get("findings", []),
        "limitations" : state.get("limitations", []),
        "recommendations" : state.get("recommendations", []),
        
    }

    # Now we will call the report agent 

    report = generate_investigation_report(
        investigation_data=investigation_data # type: ignore
    ) # type: ignore
    # return the final report of the shared state 

    return {
        "report" : report
    }