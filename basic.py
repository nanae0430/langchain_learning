from langchain_openai import ChatOpenAI
from dotenv import load_dotenv
import os
from langchain_core.messages import SystemMessage, HumanMessage, AIMessage, ToolMessage
from pydantic import BaseModel, Field


class SearchRequest(BaseModel):
    query: str = Field(description="需要检索的问题")
    top_k: int = Field(description="需要返回的文档数量")


load_dotenv()

api_key = os.getenv("DEEPSEEK_API_KEY")
base_url = os.getenv("DEEPSEEK_BASE_URL")
model = os.getenv("DEEPSEEK_MODEL") or "deepseek-flash"

client = ChatOpenAI(model=model, api_key=api_key, base_url=base_url)

# messages = [
#     SystemMessage(content="你是一个有限元仿真专家"),
#     HumanMessage(content="请简要介绍S-ALE"),
# ]

# response = client.invoke(messages)

# print(type(response))
# print(response.content)
# print(response.tool_calls)
# print(response.usage_metadata)

structured_client = client.with_structured_output(SearchRequest, method="json_mode")
response = structured_client.invoke(
    "请将以下需求转换成JSON格式，包含query和top_k字段：" "搜索Redis缓存相关的3篇文档"
)

print(type(response))
print(response)
print(response.query)
print(response.top_k)
