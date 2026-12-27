from langgraph.graph import StateGraph, START, END
from typing import TypedDict, Annotated
import operator


class State(TypedDict):
    value: int
    results: Annotated[list[int], operator.add]
    total: int


def task_a(state: State):
    return {"results": [state["value"] + 3]}


def task_b(state: State):
    return {"results": [state["value"] * 2]}


def task_c(state: State):
    return {"results": [state["value"] ** 2]}


def aggregate(state: State):
    return {"total": sum(state["results"])}


builder = StateGraph(State)

builder.add_node("a", task_a)
builder.add_node("b", task_b)
builder.add_node("c", task_c)
builder.add_node("aggregate", aggregate)
builder.add_edge(START, "a")
builder.add_edge(START, "b")
builder.add_edge(START, "c")

builder.add_edge(["a", "b", "c"], "aggregate")

builder.add_edge("aggregate", END)

graph = builder.compile()

input = State(value=5, results=[])
response = graph.invoke(input)
print(response)
