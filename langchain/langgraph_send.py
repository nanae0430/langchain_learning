import operator
from langgraph.types import Send
from typing import TypedDict, Annotated
from langgraph.graph import StateGraph, START, END


class State(TypedDict):
    numbers: list[int]
    results: Annotated[list[int], operator.add]
    total: int


class WorkState(TypedDict):
    number: int


def worker(state: WorkState):
    return {"results": [state["number"] ** 2]}


def dispatch(state: State):
    return [Send("worker", {"number": n}) for n in state["numbers"]]


def aggregate(state: State):
    return {"total": sum(state["results"])}


builder = StateGraph(State)

builder.add_node("worker", worker)
builder.add_node("aggregate", aggregate)

builder.add_conditional_edges(START, dispatch, ["worker"])

builder.add_edge("worker", "aggregate")
builder.add_edge("aggregate", END)

graph = builder.compile()

response = graph.invoke({"numbers": [2, 3, 4], "results": []})
print(response)
