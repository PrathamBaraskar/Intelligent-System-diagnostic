#!/usr/bin/env python3
"""
Intelligent System diagnostic - Streamlit Frontend

A web interface for investigating system issues using AI-generated
PowerShell diagnostics with human-in-the-loop approval.
"""

import streamlit as st
from uuid import uuid4
from typing import Optional

from graph.workflow import build_workflow
from tools.command_executor import execute_command
from schemas.command import CommandRequest, CommandExecutionResult


# Page configuration
st.set_page_config(
    page_title="Intelligent System diagnostic",
    page_icon="🔍",
    layout="wide",
    initial_sidebar_state="expanded",
)


@st.cache_resource
def get_workflow():
    """Cache the compiled workflow to avoid rebuilding."""
    return build_workflow()


def create_investigation(question: str, context: Optional[str] = None) -> dict:
    """Create the initial investigation state."""
    return {
        "investigation_id": f"INV-{uuid4().hex[:8].upper()}",
        "question": question,
        "context": context or None,
        "evidence_files": [],
        "commands": [],
        "command_results": [],
        "evidence": [],
        "hypotheses": [],
        "findings": [],
        "limitations": [],
        "recommendations": [],
        "pending_commands": [],
        "new_command_results": [],
        "cycle_count": 0,
        "analysis_summary": None,
        "needs_more_investigation": True,
        "report": None,
    }


# Initialize session state
if "investigation" not in st.session_state:
    st.session_state.investigation = None
if "workflow_results" not in st.session_state:
    st.session_state.workflow_results = None
if "approval_responses" not in st.session_state:
    st.session_state.approval_responses = {}


# ============================================================================
# Sidebar - Configuration & Status
# ============================================================================
with st.sidebar:
    st.header("🔧 Configuration")

    if st.session_state.investigation:
        inv_id = st.session_state.investigation['investigation_id'][:8]
        st.success(f"ID: `{inv_id}`")
        st.info(f"Cycles: {st.session_state.investigation.get('cycle_count', 0)}")

    st.markdown("---")
    st.header("⚙️ Controls")

    if st.button("🔄 New Investigation", type="secondary"):
        st.session_state.investigation = None
        st.session_state.workflow_results = None
        st.session_state.approval_responses = {}
        st.rerun()


# ============================================================================
# Main Header
# ============================================================================
st.title("🔍 Intelligent System diagnostic")
st.markdown("Investigate system issues with AI-assisted PowerShell diagnostics")
st.markdown("---")


# ============================================================================
# Step 1: Input Form
# ============================================================================
if not st.session_state.investigation:
    with st.form("investigation_form", clear_on_submit=True):
        col1, col2 = st.columns([2, 1])

        with col1:
            question = st.text_area(
                "Investigation Question",
                placeholder="e.g., Why is my laptop running slowly?",
                height=100,
                help="What system issue are you investigating?",
            )

            context = st.text_area(
                "Additional Context (optional)",
                placeholder="Provide more details about the issue...",
                height=150,
            )

        with col2:
            st.subheader("Example Questions")
            st.markdown("- Why is my laptop running slowly?")
            st.markdown("- Which processes are using the most CPU?")
            st.markdown("- Are there any services consuming resources?")
            st.markdown("- What disks are nearly full?")

        submitted = st.form_submit_button("🚀 Start Investigation", type="primary")

        if submitted:
            if not question.strip():
                st.error("Please enter an investigation question.")
            else:
                st.session_state.investigation = create_investigation(question, context)
                st.rerun()


# ============================================================================
# Step 2: Workflow Execution with Human-in-the-Loop
# ============================================================================
if st.session_state.investigation:
    investigation = st.session_state.investigation

    inv_question = investigation['question']
    st.subheader(f"🔎 Investigation: {inv_question[:60]}...")

    # If report already generated, skip execution
    if investigation.get("report"):
        pass

    # If no commands planned yet, plan them
    elif not investigation.get("pending_commands") and not investigation.get("command_results"):
        with st.spinner("Planning commands..."):
            try:
                from graph.nodes import plan_commands_node
                result = plan_commands_node(investigation)
                investigation.update(result)
                st.session_state.investigation = investigation
                st.rerun()
            except Exception as e:
                st.error(f"Planning error: {str(e)}")
                st.stop()

    # If commands pending, handle approvals
    elif investigation.get("pending_commands"):
        current_pending = investigation["pending_commands"]
        approved_commands = []
        waiting = False

        for cmd in current_pending:
            cmd_id = cmd.command_id
            if cmd.requires_approval:
                if cmd_id not in st.session_state.approval_responses:
                    st.session_state.approval_responses[cmd_id] = None

                resp = st.session_state.approval_responses[cmd_id]

                if resp is None:
                    waiting = True
                    with st.expander(f"⚠️ Approval Required: {cmd.command[:50]}"):
                        st.markdown(f"**Purpose:** {cmd.purpose}")
                        st.markdown(f"**Risk Level:** {cmd.risk_level.upper()}")

                        col1, col2 = st.columns(2)
                        with col1:
                            if st.button("✅ Approve", key=f"approve_{cmd_id}"):
                                st.session_state.approval_responses[cmd_id] = True
                                st.rerun()
                        with col2:
                            if st.button("❌ Reject", key=f"reject_{cmd_id}"):
                                st.session_state.approval_responses[cmd_id] = False
                                st.rerun()
                elif resp is True:
                    approved_commands.append(cmd)
                # If rejected, skip the command
            else:
                approved_commands.append(cmd)

        if waiting:
            st.info("Waiting for your approval on the commands above...")
            st.stop()

        # Execute approved commands
        if approved_commands:
            st.info(f"Executing {len(approved_commands)} command(s)...")
            progress_bar = st.progress(0)
            new_results = []

            for idx, cmd in enumerate(approved_commands):
                progress_bar.progress((idx + 1) / len(approved_commands))
                result = execute_command(cmd, user_approved=True)
                result_record = CommandExecutionResult(
                    command_id=cmd.command_id,
                    command=cmd.command,
                    purpose=cmd.purpose,
                    risk_level=cmd.risk_level,
                    status=result["status"],
                    stdout=result["stdout"],
                    stderr=result["stderr"],
                    return_code=result["return_code"],
                    timed_out=result["timed_out"],
                    truncated=result["truncated"],
                )
                new_results.append(result_record)

                if result["status"] == "success":
                    st.success(f"✓ {cmd.command[:50]}")
                elif result["status"] == "failed":
                    st.warning(f"⚠ {cmd.command[:50]} - failed")
                else:
                    st.info(f"○ {cmd.command[:50]} - {result['status']}")

            progress_bar.empty()

            investigation["pending_commands"] = []
            investigation["new_command_results"] = new_results
            investigation["command_results"].extend(new_results)
            st.session_state.investigation = investigation
            st.rerun()

    # If we have new command results, organize evidence and analyze
    elif investigation.get("new_command_results") and not investigation.get("report"):
        with st.spinner("Analyzing results..."):
            try:
                from graph.nodes import (
                    organize_evidence_node,
                    analyze_investigation_node,
                    generate_report_node,
                )
                from graph.routing import route_after_analysis

                # Organize evidence
                inv = organize_evidence_node(investigation)
                investigation.update(inv)

                # Analyze
                inv = analyze_investigation_node(investigation)
                investigation.update(inv)

                # Route: more investigation or report?
                next_step = route_after_analysis(investigation)

                if next_step == "plan_commands":
                    # Clear results for next cycle and loop back
                    investigation["new_command_results"] = []
                    investigation["pending_commands"] = []
                    st.session_state.investigation = investigation
                    st.rerun()
                else:
                    # Generate report
                    inv = generate_report_node(investigation)
                    investigation.update(inv)
                    st.session_state.investigation = investigation
                    st.session_state.workflow_results = investigation
                    st.rerun()
            except Exception as e:
                st.error(f"Analysis error: {str(e)}")
                st.stop()

    # Show cycle completion
    if st.session_state.workflow_results and st.session_state.workflow_results.get("report"):
        result = st.session_state.workflow_results
        cycle_count = result.get("cycle_count", 0)
        if cycle_count >= 1:
            st.markdown("---")
            st.success(f"✅ Investigation complete — {cycle_count} cycle(s)")


# ============================================================================
# Step 3: Results Display
# ============================================================================
if st.session_state.workflow_results:
    result = st.session_state.workflow_results

    if not result.get("report"):
        # Still running cycles
        st.info("Continuing investigation...")
    else:
        # Show final report
        st.markdown("---")
        st.markdown("## 📊 Final Investigation Report")

        report = result["report"]

        with st.expander("📄 Full Report (Structured)", expanded=False):
            st.json(report.model_dump(), expanded=False)

        # Styled report view
        st.markdown("### Summary")
        st.write(report.summary)

        if report.commands_executed:
            st.markdown("### Commands Executed")
            for cmd in report.commands_executed:
                st.code(cmd, language="powershell")

        if report.findings:
            st.markdown("### Key Findings")
            for finding in report.findings:
                st.markdown(f"- {finding}")

        if report.hypotheses:
            st.markdown("### Hypotheses")
            for hyp in report.hypotheses:
                st.markdown(f"- {hyp}")

        if report.recommendations:
            st.markdown("### Recommendations")
            for rec in report.recommendations:
                st.markdown(f"- {rec}")


# ============================================================================
# Footer
# ============================================================================
st.markdown("---")
st.caption(
    "Intelligent System Diagnostic System uses AI to generate PowerShell diagnostics. "
    "User approval is required for potentially sensitive operations."
)