from langchain_core.tools import tool
from langchain_openai import ChatOpenAI
from dotenv import load_dotenv
import os
from pydantic import BaseModel, Field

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


model_with_tools = model.bind_tools([add, multiply])

response = model_with_tools.invoke("计算12*22")
content = response.content
tool_call = response.tool_calls[0]
print(f"content:\n{content}\ntool_call:\n{tool_call}")
tool_message = multiply.invoke(tool_call)
print(f"tool_message:\n{tool_message}")
