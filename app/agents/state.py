from typing import TypedDict, Literal


class State(TypedDict):
    user_query: str

    user_id: str

    category: Literal[
        "agentic_query",
        "rag_query",
        "regular_query"
    ]

    history: list[dict[str, str]]

    response: str