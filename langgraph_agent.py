import os
from dotenv import load_dotenv
from langchain_openai import ChatOpenAI
from langgraph.prebuilt import ToolNode
from langgraph.graph import StateGraph, MessagesState, START, END
from langchain_core.tools import tool
from langchain_core.messages import HumanMessage

load_dotenv()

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

graph = builder.compile()

result = graph.invoke(
    {"messages": [HumanMessage(content="计算12*12+5")]},
    config={
        "recursion_limit": 20,
    },
    extra_body={"thinking": {"type": "disabled"}},
)

for message in result["messages"]:
    print(type(message).__name__, message.content)
