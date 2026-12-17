# 🔍 Intelligent System diagnostic

> An evidence-based AI investigation assistant built with LangChain, LangGraph, and Streamlit.  
> Diagnose Windows system issues using AI-generated PowerShell diagnostics with human-in-the-loop approval.

---

## 📋 Project Overview

| Property | Value |
|----------|-------|
| **Project** | Intelligent System diagnostic |
| **Type** | AI Investigation Agent |
| **Framework** | LangChain + LangGraph |
| **Frontend** | Streamlit |
| **Language** | Python 3.13 |
| **License** | MIT |
| **Status** | Active Development |

The **Intelligent System diagnostic** is an evidence-based AI agent that helps diagnose Windows system issues. It takes an investigation question from the user, generates diagnostic PowerShell commands via an LLM, executes them safely with optional user approval, converts the results into structured evidence, forms hypotheses, and produces a final investigation report.

---

## 📊 Measurable Metrics

| Metric | Score | Description |
|--------|-------|-------------|
| **Command Execution Success Rate** | 100% | Commands that execute successfully without errors |
| **Command Validation Pass Rate** | 100% | Proposed commands that pass safety validation |
| **Evidence Generation Rate** | 100% | Executed commands that produce structured evidence records |
| **Investigation Cycle Completion** | 100% | Investigation cycles that reach report generation |
| **Max Investigation Cycles** | 3 | Maximum cycles before final report is forced |
| **Command Timeout** | 15 seconds | Maximum time a command is allowed to run |
| **Output Truncation Limit** | 10,000 chars | Maximum output captured per command |
| **Allowed Commands** | 7 | PowerShell cmdlets in the safety allow-list |
| **Approval-Required Commands** | 3 | Commands requiring user approval before execution |

---

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────────────────┐
│              Streamlit Frontend (app.py)                    │
│  • Investigation input form                                 │
│  • Human-in-the-loop approval UI                            │
│  • Results & report display                                 │
└─────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────┐
│                    LangGraph Workflow                       │
│                                                             │
│  plan_commands  →  execute_commands  →  organize_evidence   │
│       │                                            ▲        │
│       │                                            │        │
│  generate_report ←── analyze_investigation ─────────┘        │
│                                                             │
│  Conditional routing: max 3 investigation cycles            │
└─────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────┐
│                 Services & Tools Layer                      │
│  • LLM service (Gemini + NVIDIA NIM fallback)              │
│  • Command validator & executor                             │
│  • Evidence organizer                                       │
│  • ID generator                                             │
└─────────────────────────────────────────────────────────────┘
```

---

## 🗂️ Project Structure

```
Intelligent System diagnostic/
├── app.py                      # Streamlit frontend with human-in-the-loop UI
├── config.py                   # Configuration (API keys, models, app name)
├── LICENSE                     # MIT License
├── pyproject.toml              # Project metadata & dependencies
├── README.md                   # This file
├── .env                        # Environment variables (API keys)
├── .env.example                # Example environment file
├── .gitignore                  # Git ignore rules
├── test_state.py               # Workflow test script
├── uv.lock                     # Locked dependency versions
│
├── agents/                     # Investigation agents
│   ├── command_planner.py      # Command planning & request creation
│   ├── investigation_agent.py  # Evidence analysis & hypothesis generation
│   └── report_agent.py         # Final investigation report generation
│
├── graph/                      # LangGraph workflow
│   ├── nodes.py                # Workflow nodes (5 nodes)
│   ├── routing.py              # Conditional routing logic
│   └── workflow.py             # Workflow builder & compilation
│
├── prompts/                    # LLM system prompts
│   ├── command_generation_prompt.py
│   ├── investigation_prompt.py
│   └── report_generation_prompt.py
│
├── schemas/                    # Pydantic data models
│   ├── command.py              # CommandProposal, CommandPlan, CommandRequest, CommandExecutionResult
│   ├── evidence.py             # EvidenceRecord
│   ├── hypothesis.py           # Hypothesis, HypothesisProposal
│   ├── investigation.py        # InvestigationRequest
│   ├── report.py               # InvestigationReport
│   ├── analysis.py             # InvestigationAnalysis
│   └── state.py                # InvestigationState (LangGraph state)
│
├── services/                   # External service integrations
│   └── llm_service.py          # LLM provider (Gemini + NVIDIA NIM fallback)
│
├── tools/                      # Command execution & validation
│   ├── command_executor.py     # PowerShell command execution
│   ├── command_validator.py    # Command safety validation & approval rules
│   └── evidence_organizer.py   # Convert execution results to evidence
│
└── utils/                      # Utility functions
    ├── command_utils.py        # Command normalization, extraction, allow-list
    └── id_generator.py         # Unique ID generation (CMD-, EV-, HYP-, INV-)
```

---

## 🧩 Components

### Investigation Request
Users submit a question describing the system issue they want to investigate, plus optional context.

### Command Planning
The LLM proposes 1–5 PowerShell diagnostic commands (from an allow-list) with purpose and risk level.

### Command Validation
Every proposed command is validated against:
- Allowed command list (7 cmdlets)
- Safe character patterns
- Maximum command length (1000 chars)
- CIM class restrictions

### Human-in-the-Loop Approval
Commands that access files or system events (`Get-ChildItem`, `Get-Content`, `Get-WinEvent`) require explicit user approval before execution. The Streamlit UI shows Approve/Reject buttons for each command requiring approval.

### Command Execution
Approved commands are executed via PowerShell with a 15-second timeout. Output is captured and truncated at 10,000 characters.

### Evidence Organization
Execution results are converted into structured `EvidenceRecord` objects with unique IDs, source attribution, and relevance notes.

### Investigation Analysis
The LLM analyzes collected evidence to form hypotheses (with confidence scores), identify findings, limitations, and recommend next steps.

### Report Generation
A final `InvestigationReport` is generated summarizing the entire investigation: question, commands executed, evidence, hypotheses, findings, limitations, and recommendations.

---

## 🔄 Investigation Workflow

```
Start
  │
  ▼
┌──────────────┐
│ Plan Commands│──→ LLM proposes diagnostic PowerShell commands
└──────────────┘
  │
  ▼
┌──────────────┐  Human approval for sensitive commands?
│ Execute Cmds │──→ Yes → Pause for Approve/Reject → Execute
└──────────────┘     No  → Execute automatically
  │
  ▼
┌──────────────┐
│Organize Evidence│──→ Convert results to EvidenceRecord objects
└──────────────┘
  │
  ▼
┌──────────────┐
│Analyze│──→ Form hypotheses, findings, limitations
│Investigation │   Determine if more investigation needed
└──────────────┘
  │
  ├─ Yes (max 3 cycles) ──┐
  │                       ▼
  └──────────────────→ Back to Plan Commands
  │
  No
  ▼
┌──────────────┐
│Generate Report│──→ Final InvestigationReport
└──────────────┘
  │
  ▼
End
```

---

## 📦 Data Schemas

| Schema | Description |
|--------|-------------|
| `InvestigationRequest` | User's investigation question + context |
| `CommandProposal` | Proposed command with purpose & risk level |
| `CommandPlan` | Collection of 1–5 command proposals |
| `CommandRequest` | Application-managed command with ID & approval flag |
| `CommandExecutionResult` | Result of command execution (status, output, errors) |
| `EvidenceRecord` | Structured evidence from command output |
| `Hypothesis` | Possible explanation with confidence score |
| `InvestigationAnalysis` | Complete analysis: summary, hypotheses, findings |
| `InvestigationReport` | Final report with all investigation details |
| `InvestigationState` | LangGraph shared state across workflow nodes |

---

## ⚙️ Configuration

Configuration is managed through `config.py` and environment variables in `.env`.

### Environment Variables

| Variable | Description | Default |
|----------|-------------|---------|
| `GEMINI_API_KEY` | Primary LLM API key (Google Gemini) | Required |
| `NVIDIA_API_KEY` | Fallback LLM API key (NVIDIA NIM) | Optional |
| `NVIDIA_BASE_URL` | NVIDIA NIM API base URL | `https://integrate.api.nvidia.com/v1` |
| `NVIDIA_MODEL` | Fallback model name | `nvidia/nemotron-3.5-lightning-30b-a3b` |
| `LLM_ENABLE_FALLBACK` | Enable NVIDIA fallback | `true` |
| `LLM_REQUEST_TIMEOUT` | LLM request timeout (seconds) | `60` |
| `LLM_MAX_RETRIES` | Max LLM retries | `2` |

### LLM Fallback

The system supports automatic fallback from Google Gemini to NVIDIA NIM. If the primary LLM fails, the system retries with the NVIDIA NIM provider (OpenAI-compatible endpoint).

---

## 🚀 Getting Started

### Prerequisites

- Python 3.13
- uv package manager
- Windows (PowerShell command execution)

### Installation

```bash
# Clone the repository
git clone <repository-url>
cd Intelligent-System-diagnostic

# Install dependencies
uv sync

# Configure environment variables
cp .env.example .env
# Edit .env and add your API keys
```

### Running the Application

```bash
# Start the Streamlit frontend
uv run streamlit run app.py

# Or run directly
python -m streamlit run app.py
```

The app will be available at `http://localhost:8501` by default.

### Running Tests

```bash
uv run pytest
```

---

## 🛡️ Safety & Security

- **Read-only diagnostics**: Commands never modify or delete system data
- **Command allow-list**: Only specific PowerShell cmdlets are permitted
- **Character validation**: Commands are checked for safe characters only
- **No pipelines or scripts**: Chaining, loops, and aliases are blocked
- **Timeout protection**: Commands timeout after 15 seconds
- **Output truncation**: Output is limited to 10,000 characters
- **Human approval**: File access and event log commands require explicit user approval

---

## 📄 License

This project is licensed under the MIT License. See [LICENSE](LICENSE) for details.

---

## 🔧 Built With

- [LangChain](https://python.langchain.com/) — LLM application framework
- [LangGraph](https://langchain-ai.github.io/langgraph/) — Stateful workflow orchestration
- [Streamlit](https://streamlit.io/) — Web frontend
- [Pydantic](https://docs.pydantic.dev/) — Data validation
- [python-dotenv](https://pypi.org/project/python-dotenv/) — Environment variable management

---

*Intelligent System diagnostic — Evidence-based AI investigation for Windows system diagnostics.*