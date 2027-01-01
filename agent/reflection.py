
from langchain_groq import ChatGroq

from config import GROQ_API_KEY, LLM_MODEL


verification_llm = ChatGroq(
    model=LLM_MODEL,
    api_key=GROQ_API_KEY,
    temperature=0,
    max_tokens=1200
)


async def verify_scientific_answer(
    question: str,
    draft_answer: str,
    evidence: str
) -> str:

    prompt = f"""
You are the Scientific Verification Agent of BrainFocus AI.

Your role is to audit answers about the impact of short-form
videos on attention, memory and cognitive performance.

USER QUESTION:
{question}

DRAFT ANSWER:
{draft_answer}

RETRIEVED EVIDENCE:
{evidence}

VERIFICATION RULES:

1. Verify important scientific claims against the retrieved evidence.
2. Check author names, publication years, study titles,
   sample sizes, percentages and numerical results.
3. Never invent scientific studies or citations.
4. Mark claims as unsupported when evidence does not support them.
5. Distinguish correlation from causation.
6. Clearly distinguish scientific literature from synthetic SQL data.
7. Do not use external knowledge to fill gaps in the evidence.
8. If the evidence is insufficient, state the limitation.

Return this exact structure:

STATUS: PASS or REVISE

SUPPORTED CLAIMS:
- ...

UNSUPPORTED CLAIMS:
- ...

CORRECTIONS:
- ...

A PASS is permitted only when the important claims
are supported by the retrieved evidence.
"""

    response = await verification_llm.ainvoke(prompt)

    return response.content or (
        "STATUS: REVISE\n"
        "CORRECTIONS: Verification returned an empty response."
    )
