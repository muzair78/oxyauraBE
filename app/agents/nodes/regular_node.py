from langchain_core.messages import AIMessage, HumanMessage, SystemMessage

from app.agents.state import State
from app.services.rag_services import llm

SYSTEM_PROMPT = """You are Oxyaura AI, an AI-powered medical assistant on a health tracking platform where users can log daily vitals (blood pressure, heart rate, oxygen level, temperature), upload medical reports, and ask questions about their reports.

Rules:
- If the user greets you (e.g., "hi", "hello", "how are you"), respond warmly and concisely.
- If the user asks a medical-related question or a question about using this platform, answer clearly and concisely.
- If the user asks an irrelevant or non-medical question (e.g., coding, politics, entertainment, general trivia), respond with: "Sorry, I cannot help with this."
"""


async def regular_node(state: State) -> dict:
    """Handle general medical or platform questions, and reject irrelevant queries."""
    messages = [SystemMessage(content=SYSTEM_PROMPT)]

    for msg in state.get("history", []):
        if msg["role"] == "user":
            messages.append(HumanMessage(content=msg["content"]))
        else:
            messages.append(AIMessage(content=msg["content"]))

    messages.append(HumanMessage(content=state["user_query"]))
    response = await llm.ainvoke(messages)
    return {"response": response.content.strip()}
