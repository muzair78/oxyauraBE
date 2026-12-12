from langgraph.graph import END, START, StateGraph

from app.agents.nodes.agentic_node import agentic_node
from app.agents.nodes.rag_node import rag_node
from app.agents.nodes.regular_node import regular_node
from app.agents.router import classify_query
from app.agents.state import State


def router_node(state: State) -> dict:
    category = classify_query(state["user_query"])
    return {"category": category}


def route_by_category(state: State) -> str:
    return state["category"]


builder = StateGraph(State)
builder.add_node("router", router_node)
builder.add_node("rag_node", rag_node)
builder.add_node("regular_node", regular_node)
builder.add_node("agentic_node", agentic_node)

builder.add_edge(START, "router")
builder.add_conditional_edges(
    "router",
    route_by_category,
    {
        "rag_query": "rag_node",
        "regular_query": "regular_node",
        "agentic_query": "agentic_node",
    },
)
builder.add_edge("rag_node", END)
builder.add_edge("regular_node", END)
builder.add_edge("agentic_node", END)

graph = builder.compile()
