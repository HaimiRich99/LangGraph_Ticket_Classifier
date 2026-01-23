# 🎫 AI Support Ticket Router (LangGraph + Groq)

A production-grade ticket routing system utilizing **LangGraph** for workflow orchestration and **Groq** for high-speed inference. This project automates support triage by running classification and urgency assessment in parallel.

You can edit nodes.py adding your custom categories and develop fallback strategies with cycles and human-in-the-loop.

## ✨ Features
- **Parallel Processing**: Simultaneous categorization and urgency checks.
- **Quality Gateway**: Automatically flags ambiguous or low-confidence tickets for review.
- **Structured Output**: Uses Pydantic for deterministic AI responses.
- **Telemetry**: Full execution logs and error tracking stored in state.

## 🛠️ Installation
1. Clone the repository.
2. Install dependencies: `pip install -r requirements.txt`.
3. Create a `.env` file with your `GROQ_API_KEY`.
4. Run the UI: `streamlit run main.py`.

## 📈 System Report
This architecture improves upon linear processes by reducing latency and implementing a safety threshold. Tickets failing the 70% confidence threshold are diverted to a review state, preventing misrouting.