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
    "为分析三篇RAG相关论文并生成总结制定计划。"
    "请严格按照以下JSON Schema输出：\n"
    f"{PlanRequest.model_json_schema()}"
)
print(type(response))
print(response.goal)

for i, step in enumerate(response.steps, start=1):
    print(f"{i}. {step}")
