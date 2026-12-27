from langgraph.graph import StateGraph, START, END
from typing import TypedDict, Annotated
import operator


class State(TypedDict):
    value: int
    history: Annotated[list[str], operator.add]


def add_node(state: State):
    return {"value": state["value"] + 3, "history": ["执行加法"]}


def multiply_node(state: State):
    return {"value": state["value"] * 2, "history": ["执行乘法"]}


builder = StateGraph(State)

builder.add_node("add", add_node)
builder.add_node("multiply", multiply_node)

builder.add_edge(START, "add")
builder.add_edge("add", "multiply")
builder.add_edge("multiply", END)
graph = builder.compile()

result = graph.invoke({"value": 5, "history": []})

print(result)
