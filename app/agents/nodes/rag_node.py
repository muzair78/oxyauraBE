
from langchain_core.runnables import RunnableConfig

from app.agents.state import State
from app.services.rag_services import generate_rag_answer


async def rag_node(
    state: State,
    config: RunnableConfig
):

    db = config["configurable"]["db"]

    response = await generate_rag_answer(
        question=state["user_query"],
        user_id=state["user_id"],
        db=db,
        history=state["history"]
    )

    return {
        "response": response
    }
