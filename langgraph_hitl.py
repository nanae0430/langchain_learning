from langgraph.graph import StateGraph, START, END
from typing import TypedDict, Annotated
import operator
from langgraph.types import interrupt, Command
from langgraph.checkpoint.memory import InMemorySaver

checkpointer = InMemorySaver()
config = {"configurable": {"thread_id": "session_001"}}


class State(TypedDict):
    task: str
    plan: list[str]
    approved: bool
    result: str


def plan_node(state: State):
    return {"plan": ["检索论文", "分析论文", "生成总结"]}


def approve_node(state: State):
    approved = interrupt({"question": "是否同意执行以下计划？", "plan": state["plan"]})
    return {"approved": approved}


def execute_node(state: State):
    return {"result": "任务执行成功"}


def reject_node(state: State):
    return {"result": "任务执行失败"}


def route(state: State):
    if state["approved"]:
        return "execute"
    return "reject"


builder = StateGraph(State)

builder.add_node("plan", plan_node)
builder.add_node("approve", approve_node)
builder.add_node("execute", execute_node)
builder.add_node("reject", reject_node)

builder.add_edge(START, "plan")
builder.add_edge("plan", "approve")
builder.add_conditional_edges("approve", route)
builder.add_edge("execute", END)
builder.add_edge("reject", END)

graph = builder.compile(checkpointer=checkpointer)

result = graph.invoke({"task": "分析RAG相关论文"}, config=config)
print(result["__interrupt__"])

approved = input("是否同意执行(y/n)：").strip().lower() == "y"

result = graph.invoke(Command(resume=approved), config=config)
print(result)
