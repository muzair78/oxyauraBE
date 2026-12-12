
import os
import uuid

from dotenv import load_dotenv
from sqlalchemy.ext.asyncio import AsyncSession

from langchain_groq import ChatGroq
from langchain_core.messages import (
    SystemMessage,
    HumanMessage,
    AIMessage
)

from app.model.document_chunks import DocumentChunk
from sqlalchemy import select
from app.utils.embeddings import get_embedding


load_dotenv()

llm = ChatGroq(
    api_key=os.getenv("GROQ_API_KEY"),
    model=os.getenv("GROQ_MODEL", "openai/gpt-oss-20b"),
    temperature=0.3
)


async def retrieve_relevant_chunks(
    query_embedding: list[float],
    user_id,
    db: AsyncSession,
    top_k: int = 5
) -> list[str]:

    result = await db.execute(
        select(DocumentChunk.content)
        .where(DocumentChunk.userId == user_id)
        .order_by(
            DocumentChunk.embedding.op("<->")(query_embedding)
        )
        .limit(top_k)
    )

    return [row[0] for row in result.fetchall()]


def build_prompt(context_chunks: list[str], question: str):

    context = "\n\n---\n\n".join(context_chunks)

    if not context:
        context = "No relevant medical records found."

    return f"""
    You are Oxyaura AI, a helpful medical assistant.

    Answer ONLY using the medical reports provided below.
    If information is unavailable, say so.
    Never invent medical information.

    MEDICAL REPORTS:
    {context}

    USER QUESTION:
    {question}
    """


async def generate_rag_answer(
    question: str,
    user_id: str | uuid.UUID,
    db: AsyncSession,
    history: list
) -> str:
    if isinstance(user_id, str):
        user_id = uuid.UUID(user_id)

    # Generate embedding
    query_embedding = get_embedding(question)

    # Retrieve relevant chunks
    chunks = await retrieve_relevant_chunks(
        query_embedding=query_embedding,
        user_id=user_id,
        db=db
    )

    # Build system prompt
    system_prompt = build_prompt(chunks, question)

    # Prepare conversation history
    messages = [SystemMessage(content=system_prompt)]

    for msg in history:
        role = msg["role"] if isinstance(msg, dict) else msg.role
        content = msg["content"] if isinstance(msg, dict) else msg.content
        if role == "user":
            messages.append(HumanMessage(content=content))
        else:
            messages.append(AIMessage(content=content))

    messages.append(HumanMessage(content=question))

    # Generate response
    response = await llm.ainvoke(messages)

    return response.content.strip()
