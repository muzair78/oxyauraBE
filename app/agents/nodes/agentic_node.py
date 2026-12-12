import uuid
from langchain_core.messages import AIMessage, HumanMessage, SystemMessage
from langchain_core.runnables import RunnableConfig
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.agents.state import State
from app.model.reports import Report
from app.services.rag_services import llm


async def _get_user_reports_summary(user_id: str, db: AsyncSession) -> str:
    """Fetch the count and list of uploaded reports for the user."""
    user_uuid = uuid.UUID(user_id) if isinstance(user_id, str) else user_id
    result = await db.execute(
        select(Report.documentName, Report.documentType, Report.created_at)
        .where(Report.userId == user_uuid)
        .order_by(Report.created_at.desc())
    )
    rows = result.fetchall()
    if not rows:
        return "The user has 0 uploaded reports."

    lines = [f"Total uploaded reports: {len(rows)}"]
    for idx, (name, doc_type, created_at) in enumerate(rows, start=1):
        date_str = created_at.strftime("%Y-%m-%d") if created_at else "unknown date"
        lines.append(f"{idx}. {name or 'Untitled'} ({doc_type or 'unknown type'}, uploaded {date_str})")
    return "\n".join(lines)


async def agentic_node(state: State, config: RunnableConfig) -> dict:
    """Handle agentic queries such as database lookups for user reports."""
    db: AsyncSession = config["configurable"]["db"]
    reports_summary = await _get_user_reports_summary(state["user_id"], db)

    messages = [
        SystemMessage(
            content=(
                "You are Oxyaura AI, a helpful medical assistant. "
                "Answer the user's question accurately using the database information below.\n\n"
                f"USER REPORTS DATA:\n{reports_summary}"
            )
        )
    ]

    for msg in state.get("history", []):
        if msg["role"] == "user":
            messages.append(HumanMessage(content=msg["content"]))
        else:
            messages.append(AIMessage(content=msg["content"]))

    messages.append(HumanMessage(content=state["user_query"]))
    response = await llm.ainvoke(messages)
    return {"response": response.content.strip()}
