from langchain_core.messages import HumanMessage, SystemMessage

from prompts.investigation_prompt import INVESTIGATION_PROMPT
from schemas.analysis import HypothesisProposal, InvestigationAnalysis
from schemas.evidence import EvidenceRecord
from schemas.hypothesis import Hypothesis
from services.llm_service import get_llm
from utils.id_generator import generate_id

def analyze_investigation(
        question : str, 
        evidence : list[EvidenceRecord],
        context : str | None = None
) -> InvestigationAnalysis:
    """
    Analyze collected evidence and generate investigation hypothesis.
    """

    #get the llm 

    llm = get_llm()

    # Require the element to return the record in a structured schema which is investigation analysis.

    structured_llm = llm.with_structured_output(InvestigationAnalysis)

    # Now we will go through each record in the evidence and then convert the record into Jason and store it into a variable 
    # Model dump is used to convert into dictionary.

    evidence_data = [
        item.model_dump() for item in evidence
    ]

    # investigation details 

    user_message = f"""
Investigation question:
{question}

Additional Context:
{context or "No additional context was provided"}

Collected evidence:
{evidence_data}

Analyze the evidence and return your investigation analysis

"""
    response = structured_llm.invoke([
        SystemMessage(content = INVESTIGATION_PROMPT),
        HumanMessage(content = user_message)
    ])

    return response


def create_hypothesis(
        analysis : InvestigationAnalysis,
        evidence : list[EvidenceRecord]
) -> list[Hypothesis]:
    """
    Convert LLM Hypothesis proposals into application-managed
    Hypothesis objects with unique id 
    
    """

    # Collect id of evidence that actaully exists

    valid_evidence_id = {
        item.evidence_id for item in evidence
    }

    hypothesis = [] 

    for proposal in analysis.hypotheses:

        #keep only the evidence ids that exist in our evidence records 

        supporting_ids = [
            evidence_id
            for evidence_id in proposal.supporting_evidence
            if evidence_id in valid_evidence_id
        ] 
        # So what we are doing here is. The hypothesis field In analysis means the investigation analysis. 
        # Has the class schema of hypothesis, proposal OK So we are getting the supporting evidence from that proposal, 
        # getting the evidence ID from it and checking whether the same evidence ID is there in. 
        # A valid evidence ID we have created above this block of code. And only if the evidence ID matches in both. 
        # Only then we will consider that evidence ID and rest will not be considered as a supporting evidence.

        contradicting_ids = [
            evidence_id
            for evidence_id in proposal.contradicting_evidence
            if evidence_id in valid_evidence_id
        ] # same here

        hypotheses = Hypothesis(
            hypothesis_id= generate_id("HYP"),
            statement = proposal.statement,
            supporting_evidence= supporting_ids,
            contradicting_evidence= contradicting_ids,
            confidence = proposal.confidence,
            status = "untested"

        )

        hypothesis.append(hypotheses)

    return hypothesis


