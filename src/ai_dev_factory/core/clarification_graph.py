from typing import TypedDict

from langgraph.graph import StateGraph, START, END
from langgraph.checkpoint.memory import MemorySaver

from langgraph.types import Command

from ai_dev_factory.agents.clarification_agent import (
    clarification_node,
)


class WorkflowState(TypedDict):
    requirement_analysis: dict
    semantic_validation: dict
    clarification_questions: list[str]
    clarification_responses: dict[str, str]


builder = StateGraph(WorkflowState)

builder.add_node("clarification", clarification_node)

builder.add_edge(START, "clarification")
builder.add_edge("clarification", END)

checkpointer = MemorySaver()

clarification_graph = builder.compile(
    checkpointer=checkpointer
)