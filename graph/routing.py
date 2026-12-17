MAX_INVESTIGATION_CYCLES = 3

def route_after_analysis(state):
    """
    Decide whether the investigation should continue
    or generate the final report 
    """

    cycle_count = state.get("cycle_count", 0)

    needs_more_investigation = state.get("needs_more_investigation", False)

    if ( 
        needs_more_investigation
        and cycle_count < MAX_INVESTIGATION_CYCLES
    ):
        return "plan_commands"

    return "generate_report"

