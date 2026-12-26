from langchain_openai import ChatOpenAI
from dotenv import load_dotenv
import os
from langchain_core.messages import SystemMessage, HumanMessage, AIMessage, ToolMessage
from pydantic import BaseModel, Field

load_dotenv()

api_key = os.getenv("DEEPSEEK_API_KEY")
base_url = os.getenv("DEEPSEEK_BASE_URL")
model_type = os.getenv("DEEPSEEK_MODEL") or "deepseek-flash"

model = ChatOpenAI(model=model_type, api_key=api_key, base_url=base_url)

messages = [
    SystemMessage(content="你是一个有限元仿真专家"),
    HumanMessage(content="请简要介绍S-ALE"),
]

response = model.invoke(messages)

print(type(response))
print(response.content)
print(response.tool_calls)
print(response.usage_metadata)
