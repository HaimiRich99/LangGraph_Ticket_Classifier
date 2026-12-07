# Support Ticket Router (LangGraph + Groq)

A small LangGraph workflow that classifies a customer support ticket, rates its urgency in parallel, and routes it to a team, with a Streamlit front end.

## What it does

Paste a ticket into the Streamlit page and the graph returns:

- **Category**: Billing, Technical, Feature, Account or Other, plus a confidence score and an "ambiguous" flag (structured output via a Pydantic schema)
- **Urgency**: Low, Medium, High or Urgent
- **Routing decision**: `Senior Engineering Team` if the ticket is Urgent or Technical, otherwise `<Category> Department`
- **Logs and errors** collected in the graph state and shown in an expandable panel

## How it works

```mermaid
flowchart LR
    S([START]) --> C[classifier]
    S --> U[urgency]
    C -- "confidence < 0.7 or ambiguous" --> H[human_review]
    C -- otherwise --> R[router]
    U --> R
    R --> E([END])
    H --> E
```

- `src/graph/state.py`: `TicketState` (a `TypedDict`). `logs` uses an `operator.add` reducer so parallel nodes can append to it without overwriting each other.
- `src/graph/nodes.py`: the four nodes. All LLM calls go to `llama-3.1-8b-instant` on Groq at temperature 0.
  - `classifier_node` calls `with_structured_output(ClassificationResult)` and catches exceptions into `errors`.
  - `urgency_node` asks for a single urgency label.
  - `router_node` applies the rule-based routing above.
  - `human_review_node` is a placeholder. It only logs that review was bypassed.
- `main.py`: builds the `StateGraph`, adds the conditional "quality gateway" edge, and runs it with `ainvoke` from Streamlit.

`classifier` and `urgency` both start from `START`, so they run in the same step. Because `urgency` always feeds `router`, the router still runs when a ticket is sent to `human_review`. In practice the gateway flags a low-confidence ticket rather than holding it back.

## Run it

Requires Python 3.10+ and a [Groq API key](https://console.groq.com/).

```bash
git clone https://github.com/HaimiRich99/LangGraph_Ticket_Classifier.git
cd LangGraph_Ticket_Classifier
python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
echo "GROQ_API_KEY=your_key_here" > .env
streamlit run main.py
```

Example input: `I was charged twice this month and the app keeps logging me out.`

## Stack

Python, LangGraph, LangChain (`langchain-groq`), Groq (Llama 3.1 8B Instant), Pydantic, Streamlit, python-dotenv.

## What I learned / next steps

- Fan-out from `START` gives parallel nodes for free in LangGraph, but shared state keys need reducers (`Annotated[list, operator.add]`) or the parallel writes conflict.
- The confidence score is the model's own estimate, not a calibrated probability. A labelled ticket set to measure accuracy and calibrate the 0.7 threshold is the obvious next step.
- Next: turn `human_review` into a real human-in-the-loop step with `langgraph.types.interrupt` and a checkpointer, and make the router wait for the review result instead of running in parallel with it.
- Add a fallback for when the classifier fails (right now a failed classification leaves `confidence` unset) and a few unit tests per node.
