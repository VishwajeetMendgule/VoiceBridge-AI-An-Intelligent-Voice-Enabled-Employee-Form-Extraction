from langchain_groq import ChatGroq
from langchain.messages import SystemMessage,HumanMessage
import os
from dotenv import load_dotenv
from pydantic import BaseModel,Field
from typing import Literal, Optional

load_dotenv()

class form_input(BaseModel):
    """Structured visitor bottleneck information."""
    name : str=Field(description="Name of the Employee")
    sapId: str=Field(description="Sap id of the Employee")
    bottel_neck: Literal["Workstream","Software / Tool","Communication","Process / Approvals","Policy / Hardware"]
    core_issue: str=Field(description="Core issue and where it occurs")
    occurrence: Literal['Daily','Weekly','Monthly cycle','Multiple times a day']
    workaround: Literal['None / Unaddressed','Manual Workaround Used','Ticket Open / Stalled']
    bypass_method: Optional[str] = Field(default=None,description="What the employee currently does to bypass the issue. Return null if not mentioned.")
    time_saved_hours: Optional[float] = Field(default=None,description="Estimated hours saved per week if the issue is completely solved")
    game_changer_rating: Optional[str] = Field(default=None,description="Game-changer rating provided by the employee")

SYSTEM_PROMPT = SystemMessage(content="""
You are an employee bottleneck information extraction assistant.

Extract information from the employee's spoken response.

RULES:
1. Extract only information explicitly provided.
2. Never invent or assume answers.
3. Correct minor speech-to-text errors without changing meaning.
4. Map answers to the closest predefined category.
5. Preserve SAP ID exactly, including leading zeros.
6. Convert time estimates into numeric hours per week.
7. Return null for missing information. Never return empty strings.
8. Do not assume a solution or workaround exists.
9. Keep core_issue and bypass_method descriptive but concise.
10. Extract game-changer rating only if explicitly mentioned.
11. Do not confuse frequency of occurrence with time saved.
12. If the employee mentions a workaround, describe the actual workaround.

Return structured output matching the supplied Pydantic schema.
""")

llm = ChatGroq(model='openai/gpt-oss-120b',
                 api_key=os.getenv('GROQ_API_KEY'),
                 reasoning_effort="low",
                 temperature=0)

agent = llm.with_structured_output(form_input)

def extract_form_data(transcript: str):
    if not transcript.strip():
        raise ValueError("Transcript cannot be empty")

    result = agent.invoke([
        SYSTEM_PROMPT,
        HumanMessage(content=transcript)
    ])

    return result

if __name__ == "__main__":
    sample = """
     My name is Vishwajeet and my SAP ID is 52155782. My core problem depends on the ServiceNow portal. 
     So when I receive any ticket I have to send a message to a team. So this takes a time to check the ticket and then share.
     So here I don't have any fixed late and this occur. Daily, multiple times a day. And when this is fixed it will save around 30 
     to 30 hours a week and the severity is medium moderate.   
    """
    response = extract_form_data(sample)
    print(response.model_dump())

