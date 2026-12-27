from typing import TypedDict, Annotated
import operator
from langgraph.types import Send
from langchain_openai import ChatOpenAI
from dotenv import load_dotenv
import os
from langgraph.graph import StateGraph, START, END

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


class State(TypedDict):
    question: str
    documents: list[str]
    analyses: Annotated[list[str], operator.add]
    summary: str


class WorkerState(TypedDict):
    question: str
    document: str


def dispatch(state: State):
    return [
        Send("analyse", {"question": state["question"], "document": document})
        for document in state["documents"]
    ]


def analyse(state: WorkerState):
    response = model.invoke(
        f"提取以下文档中与用户问题相关的信息，"
        f"无需独立回答完整问题，结果将由汇总节点综合处理。\n"
        f"问题：{state['question']}\n"
        f"文档：{state['document']}"
    )
    return {"analyses": [response.content]}


def summary(state: State):
    response = model.invoke(
        f"根据所有文档的分析结果，综合回答用户问题。\n"
        f"问题：{state['question']}\n" + "\n\n".join(state["analyses"])
    )
    return {"summary": response.content}


builder = StateGraph(State)

builder.add_node("analyse", analyse)
builder.add_node("summary", summary)

builder.add_conditional_edges(START, dispatch, ["analyse"])
builder.add_edge("analyse", "summary")
builder.add_edge("summary", END)

graph = builder.compile()

response = graph.invoke(
    {
        "question": "比较三种RAG检索方法的特点",
        "documents": [
            "BM25通过词频和逆文档频率进行关键词检索。",
            "Dense Retrieval通过向量相似度进行语义检索。",
            "Hybrid Retrieval结合稀疏检索和稠密检索的优势。",
        ],
        "analyses": [],
    }
)

print(response)
