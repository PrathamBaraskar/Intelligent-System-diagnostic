
from uuid import uuid4

from graph.workflow import build_workflow


def main():

    # STEP 1: Build the LangGraph workflow
    print("\nBuilding AI Detective Workflow...")

    workflow = build_workflow()

    print("Workflow compiled successfully!")

    # STEP 2: Prepare the initial investigation state
    initial_state = {
        "investigation_id": f"INV-{uuid4().hex[:8].upper()}",

        "question": "Why is my laptop running slowly?",

        "context": (
            "My laptop becomes slow when I use Chrome and Brave. "
            "I want to investigate memory, CPU and disk usage."
        ),

        "evidence_files": [],

        # Cumulative investigation history
        "commands": [],
        "command_results": [],
        "evidence": [],
        "hypotheses": [],
        "findings": [],
        "limitations": [],
        "recommendations": [],

        # Current investigation cycle
        "pending_commands": [],
        "new_command_results": [],

        # Analysis state
        "cycle_count": 0,
        "analysis_summary": None,
        "needs_more_investigation": True,

        # Final report
        "report": None,
    }

    print("\nStarting Investigation...")
    print("Investigation ID:", initial_state["investigation_id"])
    print("Question:", initial_state["question"])

    # STEP 3: Execute the entire LangGraph workflow
    result = workflow.invoke(initial_state)

    # STEP 4: Display investigation statistics
    print("\n" + "=" * 60)
    print("INVESTIGATION COMPLETED")
    print("=" * 60)

    print("\nInvestigation ID:", result["investigation_id"])
    print("Completed Analysis Cycles:", result["cycle_count"])
    print("Total Planned Commands:", len(result["commands"]))
    print("Total Command Results:", len(result["command_results"]))
    print("Total Evidence Records:", len(result["evidence"]))
    print("Total Hypotheses:", len(result["hypotheses"]))

    # STEP 5: Display executed commands
    print("\nEXECUTION RESULTS")
    print("-" * 60)

    for item in result["command_results"]:
        print(f"\nCommand: {item.command}")
        print(f"Status: {item.status}")
        print(f"Return Code: {item.return_code}")

    # STEP 6: Display findings
    print("\nINVESTIGATION FINDINGS")
    print("-" * 60)

    for finding in result["findings"]:
        print("-", finding)

    # STEP 7: Display hypotheses
    print("\nGENERATED HYPOTHESES")
    print("-" * 60)

    for hypothesis in result["hypotheses"]:
        print(f"\nID: {hypothesis.hypothesis_id}")
        print(f"Statement: {hypothesis.statement}")
        print(f"Confidence: {hypothesis.confidence}")
        print(f"Status: {hypothesis.status}")

    # STEP 8: Display final report
    print("\nFINAL INVESTIGATION REPORT")
    print("=" * 60)

    report = result["report"]

    if report:
        print(report.model_dump_json(indent=2))
    else:
        print("No final report was generated.")


if __name__ == "__main__":
    main()
