from typing import Literal
from pydantic import BaseModel, Field
from langchain_groq import ChatGroq


class QueryCategory(BaseModel):

    category: Literal[
        "agentic_query",
        "rag_query",
        "regular_query"
    ] = Field(
        description="Category of the user's query"
    )


llm = ChatGroq(
    model="openai/gpt-oss-20b",
    temperature=0
)

classifier = llm.with_structured_output(QueryCategory)


def classify_query(user_query: str):
    try:
        result = classifier.invoke(
            f"""
            Classify the following user query into exactly
            one of these categories:

            1. agentic_query: Requires external tools,
               actions, database lookups (e.g. counting how many
               reports/documents a user has, listing uploaded files),
               research, or multi-step reasoning.

            2. rag_query: Requires reading the medical content
               inside uploaded documents or stored knowledge.

            3. regular_query: General questions that
               don't require tools or document retrieval.

            User query: {user_query}
            """
        )

        print(f"Category: {result.category}")
    except Exception:
        return "regular_query"

    return result.category
