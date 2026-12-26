from langchain_core.tools import tool
from langchain_openai import ChatOpenAI
from dotenv import load_dotenv
import os
from langchain_core.messages import HumanMessage

load_dotenv()
api_key = os.getenv("DEEPSEEK_API_KEY")
base_url = os.getenv("DEEPSEEK_BASE_URL")
model_type = os.getenv("DEEPSEEK_MODEL") or "deepseek-flash"

model = ChatOpenAI(
    model=model_type,
    api_key=api_key,
    base_url=base_url,
    extra_body={"thinking": {"type": "disabled"}},
)


@tool
def add(a: int, b: int) -> int:
    """计算两个整数的和。"""
    return a + b


@tool
def multiply(a: int, b: int) -> int:
    """计算两个整数的乘积。"""
    return a * b


tools = [add, multiply]
tool_map = {tool.name: tool for tool in tools}

messages = [HumanMessage(content="计算12*22")]
model_with_tools = model.bind_tools(tools)

tool_response = model_with_tools.invoke("计算12*22+5")
messages.append(tool_response)
for tool_call in tool_response.tool_calls:
    print(f"tool_call:\n{tool_call}")
    tool_message = tool_map[tool_call["name"]].invoke(tool_call)
    print(f"tool_message:\n{tool_message}")
    messages.append(tool_message)

response = model_with_tools.invoke(messages)

print(type(response))
print(response.content)
print(response.tool_calls)
print(response.usage_metadata)
