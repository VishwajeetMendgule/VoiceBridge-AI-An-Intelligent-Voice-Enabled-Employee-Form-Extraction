from langchain_groq import ChatGroq
from langchain.messages import SystemMessage,HumanMessage
import os
from dotenv import load_dotenv
from pydantic import BaseModel,Field
from typing import Literal, Optional
import time

load_dotenv()

class form_input(BaseModel):
    """Structured visitor bottleneck information."""
    name: Optional[str] = Field(default=None,description="Employee name, if identifiable from the transcript.")
    sapId: Optional[str] = Field(default=None,description="Employee SAP ID. Preserve digits and leading zeros exactly.")
    bottel_neck: Optional[Literal["Workstream","Software / Tool","Communication","Process / Approvals","Policy / Hardware"]] = Field(default=None,description="Map the employee's description to the closest matching category.")
    core_issue: Optional[str] = Field(default=None,description="Main workplace problem. Extract even if explained informally.")
    occurrence: Optional[Literal["Daily","Weekly","Monthly cycle","Multiple times a day"]] = Field(default=None,description="Frequency of the problem.")
    workaround: Optional[Literal["None / Unaddressed","Manual Workaround Used","Ticket Open / Stalled"]] = Field(default=None,description="Current status of the workaround or ticket.")
    bypass_method: Optional[str] = Field(default=None,description="Actual workaround described by the employee.")
    time_saved_hours: Optional[float] = Field(default=None,description="Estimated hours saved per week if the issue is completely solved")
    game_changer_rating: Optional[str] = Field(default=None,description="Game-changer rating provided by the employee")

SYSTEM_PROMPT = SystemMessage(content="""
Extract employee feedback into the provided structured schema.

Understand informal speech, incomplete sentences and minor transcription errors.
Map descriptions to the closest predefined categories.
Extract every understandable field independently.
Use null for missing or unclear information.
Never invent details.

Categories:
- Workstream: tasks/workload
- Software / Tool: applications/systems
- Communication: coordination/follow-ups
- Process / Approvals: processes/approval delays
- Policy / Hardware: restrictions/equipment

Occurrence: Daily, Weekly, Monthly cycle, Multiple times a day.
Workaround: None / Unaddressed, Manual Workaround Used, Ticket Open / Stalled.

Preserve SAP IDs. Convert time saved to numeric weekly hours.
Do not confuse occurrence with time saved.
""")

llm = ChatGroq(model='openai/gpt-oss-120b',
                 api_key=os.getenv('GROQ_API_KEY'),
                 reasoning_effort="low",
                 temperature=0)

agent = llm.with_structured_output(form_input)

def extract_form_data(transcript: str):
    if not transcript.strip():
        raise ValueError("Transcript cannot be empty")

    messages = [
        SYSTEM_PROMPT,
        HumanMessage(content=transcript)
    ]

    for attempt in range(2):
        try:
            result = agent.invoke(messages)
            return result

        except Exception as error:
            print(f"Extraction attempt {attempt + 1} failed: {error}")

            if attempt == 0:
                time.sleep(2)
            else:
                raise RuntimeError(
                    "Extraction failed. Please try again."
                ) from error


    return result

if __name__ == "__main__":
    sample = """
    My name is Vishwajeet and my SAP ID is 52155782.

    Whenever I get a ticket in ServiceNow, I have to manually
    check it and send a message to another team.

    This happens many times every day.

    If this process is improved, I think I can save around
    3 hours every week.

    I currently use manual emails as a workaround.
    """
    response = extract_form_data(sample)
    print(response.model_dump())

