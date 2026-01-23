from typing import TypedDict, List, Annotated, Optional
import operator

class TicketState(TypedDict):
    ticket_content: str
    category: str
    confidence: float
    urgency_level: str
    routing_decision: str
    is_ambiguous: bool
    errors: List[str]
    logs: Annotated[List[str], operator.add]