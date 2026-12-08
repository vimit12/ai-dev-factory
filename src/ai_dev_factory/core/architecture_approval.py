from typing import TypedDict

from langgraph.graph import StateGraph, START, END
from langgraph.checkpoint.memory import MemorySaver
from langgraph.types import interrupt


class ApprovalState(TypedDict):
    architecture: dict
    architecture_review: dict
    approval_status: str
    human_feedback: str


def approval_node(state: ApprovalState):

    decision = interrupt({
        "message": "Architecture requires human approval.",
        "architecture": state["architecture"],
        "review": state["architecture_review"],
        "available_actions": ["approve", "revise", "reject"],
    })

    return {
        "approval_status": decision["decision"],
        "human_feedback": decision.get("feedback", ""),
    }


builder = StateGraph(ApprovalState)

builder.add_node("approval", approval_node)

builder.add_edge(START, "approval")
builder.add_edge("approval", END)

checkpointer = MemorySaver()

architecture_approval_graph = builder.compile(
    checkpointer=checkpointer
)