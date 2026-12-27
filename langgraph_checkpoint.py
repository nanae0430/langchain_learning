import os
from dotenv import load_dotenv
from langchain_openai import ChatOpenAI
from langgraph.prebuilt import ToolNode
from langgraph.graph import StateGraph, MessagesState, START, END
from langchain_core.tools import tool
from langchain_core.messages import HumanMessage
from langgraph.checkpoint.memory import InMemorySaver

load_dotenv()
checkpointer = InMemorySaver()
api_key = os.getenv("DEEPSEEK_API_KEY")
base_url = os.getenv("DEEPSEEK_BASE_URL")
model_type = os.getenv("DEEPSEEK_MODEL") or "deepseek-flash"

model = ChatOpenAI(
    model=model_type,
    api_key=api_key,
    base_url=base_url,
)


@tool
def add(a: int, b: int) -> int:
    """计算两个整数的和。"""
    return a + b


@tool
def multiply(a: int, b: int) -> int:
    """计算两个整数的乘积。"""
    return a * b


model_with_tools = model.bind_tools([add, multiply])


def llm_node(state: MessagesState):
    response = model_with_tools.invoke(state["messages"])
    return {"messages": [response]}


tool_node = ToolNode([add, multiply])


def route(state: MessagesState):
    if state["messages"][-1].tool_calls:
        return "tools"

    return END


builder = StateGraph(MessagesState)

builder.add_node("llm", llm_node)
builder.add_node("tools", tool_node)
builder.add_edge(START, "llm")
builder.add_conditional_edges("llm", route)
builder.add_edge("tools", "llm")

graph = builder.compile(checkpointer=checkpointer)
config_1 = {"configurable": {"thread_id": "session_001"}}
config_2 = {"configurable": {"thread_id": "session_002"}}
# 1
print("-" * 10, 1, "-" * 10)
result = graph.invoke(
    {"messages": [HumanMessage(content="我是小明")]},
    config=config_1,
    extra_body={"thinking": {"type": "disabled"}},
)

for message in result["messages"]:
    print(type(message).__name__, message.content)

# 2
print("-" * 10, 2, "-" * 10)
result = graph.invoke(
    {"messages": [HumanMessage(content="我是谁")]},
    config=config_1,
    extra_body={"thinking": {"type": "disabled"}},
)

for message in result["messages"]:
    print(type(message).__name__, message.content)

# 3
print("-" * 10, 3, "-" * 10)
result = graph.invoke(
    {"messages": [HumanMessage(content="我是谁")]},
    config=config_2,
    extra_body={"thinking": {"type": "disabled"}},
)

for message in result["messages"]:
    print(type(message).__name__, message.content)
snapshot = graph.get_state(config_1)

print("-" * 30)
print(snapshot.values)
print("-" * 30)
print(snapshot.next)
print("-" * 30)
print(snapshot.config)
print("-" * 30)

for snapshot in graph.get_state_history(config_1):
    print("Checkpoint:", snapshot.config)
    print("Next:", snapshot.next)
    print("State:", snapshot.values)
    print("-" * 30)
