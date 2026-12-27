from typing import TypedDict
from langgraph.graph import StateGraph, START, END


class State(TypedDict):
    value: int


def add(state: State):
    return {"value": state["value"] + 3}


def multiply(state: State):
    return {"value": state["value"] * 2}


def square(state: State):
    return {"value": state["value"] ** 2}


sub_builder = StateGraph(State)

sub_builder.add_node("add", add)
sub_builder.add_node("multiply", multiply)

sub_builder.add_edge(START, "add")
sub_builder.add_edge("add", "multiply")
sub_builder.add_edge("multiply", END)

sub_graph = sub_builder.compile()

builder = StateGraph(State)

builder.add_node("calculate", sub_graph)
builder.add_node("square", square)

builder.add_edge(START, "calculate")
builder.add_edge("calculate", "square")
builder.add_edge("square", END)

graph = builder.compile()

response = graph.invoke({"value": 5})
print(response)
