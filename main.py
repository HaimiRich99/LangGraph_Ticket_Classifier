import streamlit as st
import asyncio
from src.graph.state import TicketState
from src.graph.nodes import classifier_node, urgency_node, router_node, human_review_node
from langgraph.graph import StateGraph, START, END

st.set_page_config(page_title="AI Ticket Router Pro", layout="wide")
st.title("🎫 Support Intelligence Dashboard")

def build_app():
    builder = StateGraph(TicketState)
    builder.add_node("classifier", classifier_node)
    builder.add_node("urgency", urgency_node)
    builder.add_node("router", router_node)
    builder.add_node("human_review", human_review_node)

    builder.add_edge(START, "classifier")
    builder.add_edge(START, "urgency")

    # Quality Gateway logic
    def quality_gateway(state: TicketState):
        if state["confidence"] < 0.7 or state["is_ambiguous"]:
            return "human_review"
        return "router"

    builder.add_conditional_edges("classifier", quality_gateway, 
                                  {"human_review": "human_review", "router": "router"})
    builder.add_edge("urgency", "router")
    builder.add_edge(["human_review", "router"], END)
    return builder.compile()

app = build_app()

# Input Section
with st.container():
    user_input = st.text_area("Customer Ticket Content:", placeholder="e.g., My database is down!")
    submit_btn = st.button("Route Ticket")

if submit_btn and user_input:
    initial_state = {"ticket_content": user_input, "logs": [], "errors": []}
    with st.spinner("Processing through Graph Workflow..."):
        result = asyncio.run(app.ainvoke(initial_state))

    # --- UI ENHANCEMENTS ---
    st.divider()
    col1, col2, col3 = st.columns(3)
    col1.metric("Target Department", result["routing_decision"])
    col2.metric("AI Confidence", f"{result['confidence']*100:.1f}%")
    col3.metric("Urgency Level", result["urgency_level"])

    with st.expander("🛠️ Developer Console & Telemetry"):
        st.write("**Process Logs:**")
        for log in result['logs']:
            st.caption(f"✔️ {log}")
        if result["errors"]:
            st.error(f"System Errors: {result['errors']}")