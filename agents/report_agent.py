from langchain_core.messages import HumanMessage, SystemMessage

from schemas.report import InvestigationReport
from services.llm_service import get_llm
from prompts.report_generation_prompt import REPORT_GENERATION_PROMPT

def generate_investigation_report(
        investigation_data : dict,

) -> InvestigationReport:
    """
    Generate a structured investigation report
    using the final investigation data.
    """

    #get llm 

    llm = get_llm()

    structured_llm = llm.with_structured_output(InvestigationReport)

    user_message = f"""
Here is the completed investigation data :
{investigation_data}

Generate the final investigation report using only the information provided above

"""

    #send the Prompt an investigation data to  Grok.

    response = structured_llm.invoke([
        SystemMessage(content = REPORT_GENERATION_PROMPT),
        HumanMessage(content = user_message)
    ])

    return response