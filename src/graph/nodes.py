from dotenv import load_dotenv
from langchain_groq import ChatGroq
from src.graph.state import TicketState
from pydantic import BaseModel, Field
from langgraph.types import interrupt

load_dotenv()
llm = ChatGroq(model="llama-3.1-8b-instant", temperature=0)

class ClassificationResult(BaseModel):
    category: str = Field(description="Billing, Technical, Feature, Account or Other")
    confidence: float = Field(description="Score 0.0-1.0 reflecting AI certainty")
    is_ambiguous: bool = Field(description="True if the request is vague")

async def classifier_node(state: TicketState):
    structured_llm = llm.with_structured_output(ClassificationResult)
    prompt = f"Classify this support ticket: {state['ticket_content']}"
    try:
        result = await structured_llm.ainvoke(prompt)
        return {
            "category": result.category, 
            "confidence": result.confidence,
            "is_ambiguous": result.is_ambiguous,
            "logs": [f"AI categorized as {result.category} with {result.confidence} confidence."]
        }
    except Exception as e:
        return {"errors": [f"Classifier Error: {str(e)}"], "logs": ["Node failed"]}

async def urgency_node(state: TicketState):
    prompt = f"Rate urgency (Low, Medium, High, Urgent) for: {state['ticket_content']}. Return only the level."
    response = await llm.ainvoke(prompt)
    return {
        "urgency_level": response.content.strip(), 
        "logs": [f"Urgency assessed as: {response.content.strip()}"]
    }

def router_node(state: TicketState):
    if "Urgent" in state["urgency_level"] or "Technical" in state["category"]:
        decision = "Senior Engineering Team"
    else:
        decision = f"{state['category']} Department"
    return {"routing_decision": decision, "logs": [f"Routed to {decision}"]}

async def human_review_node(state: TicketState):
    # This remains as a placeholder for HITL integration
    return {"logs": ["Human review bypassed for demo."]}