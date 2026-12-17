from langgraph.graph import StateGraph, START, END

from schemas.state import InvestigationState

from graph.nodes import ( plan_commands_node,
                         execute_commands_node,
                         organize_evidence_node,
                         analyze_investigation_node,
                         generate_report_node)

from graph.routing import route_after_analysis


def build_workflow():
    """
    Build and compile the AI Investigation workflow.
    """

    # now we will create a stategraph using our shared state schema.

    workflow = StateGraph(InvestigationState)

    # register all five workflow nodes.

    workflow.add_node("plan_commands", plan_commands_node)
    workflow.add_node("execute_commands", execute_commands_node)
    workflow.add_node("organize_evidence", organize_evidence_node)
    workflow.add_node("analyze_investigation", analyze_investigation_node)
    workflow.add_node("generate_report", generate_report_node)


    # define where the workflow starts. 

    workflow.add_edge(START, 'plan_commands')

    # connect the normal execution sequence 

    workflow.add_edge("plan_commands", "execute_commands")
    workflow.add_edge("execute_commands", "organize_evidence")
    workflow.add_edge("organize_evidence", "analyze_investigation")

    # add conditional routing after this 


    workflow.add_conditional_edges(
        "analyze_investigation", route_after_analysis,
        {
            "plan_commands" : "plan_commands",
            "generate_report" : "generate_report"
        },

    )

    # connecting report generation to the end 
    workflow.add_edge("generate_report", END)

    # compile the workflow 

    compiled_workflow = workflow.compile()

    return compiled_workflow


