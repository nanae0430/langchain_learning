from langchain_openai import ChatOpenAI
from dotenv import load_dotenv
import os
from langchain_core.messages import SystemMessage, HumanMessage, AIMessage, ToolMessage
from pydantic import BaseModel, Field

load_dotenv()


class PlanRequest(BaseModel):
    goal: str = Field(description="任务目标")
    steps: list[str] = Field(description="任务执行步骤")


api_key = os.getenv("DEEPSEEK_API_KEY")
base_url = os.getenv("DEEPSEEK_BASE_URL")
model_type = os.getenv("DEEPSEEK_MODEL") or "deepseek-flash"

model = ChatOpenAI(api_key=api_key, base_url=base_url, model=model_type)
structured_model = model.with_structured_output(PlanRequest, method="json_mode")

response = structured_model.invoke(
    "请将以下需求转换成JSON格式，包含goal和steps字段："
    "为“分析三篇 RAG 相关论文并生成总结”生成结构化任务计划"
)

print(type(response))
print(response.content)
print(response.tool_calls)
print(response.usage_metadata)
