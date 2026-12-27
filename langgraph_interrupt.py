from langgraph.graph import StateGraph, START, END
from typing import TypedDict, Annotated
import operator
from langgraph.types import interrupt, Command
from langgraph.checkpoint.memory import InMemorySaver

checkpointer = InMemorySaver()
config = {"configurable": {"thread_id": "session_001"}}


class State(TypedDict):
    task: str
    approved: bool


def approve_node(state: State):
    print("开始审核")
    apporved = interrupt("是否确认执行当前任务？")
    return {"approved": apporved}


builder = StateGraph(State)
builder.add_node("approve", approve_node)

builder.add_edge(START, "approve")
builder.add_edge("approve", END)

graph = builder.compile(checkpointer=checkpointer)

result = graph.invoke({"task": "分析RAG论文"}, config=config)

print(graph.get_state(config).next)

result = graph.invoke(Command(resume=True), config=config)

print(result)
