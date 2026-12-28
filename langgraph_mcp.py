import asyncio, os
from langchain.mcp import MCPAdapter
from langgraph.graph import StateGraph, MessagesState, START, END
from langgraph.prebuilt import ToolNode
from langchain_core.messages import HumanMessage
from langchain_openai import ChatOpenAI
from dotenv import load_dotenv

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


async def main():
    async with MCPAdapter("http://127.0.0.1:8002/mcp") as adapter:

        tools = await adapter.list_tools()

        print([tool.name for tool in tools])

        model_with_tools = model.bind_tools(tools)

        async def llm_node(state: MessagesState):
            response = await model_with_tools.ainvoke(state["messages"])
            return {"messages": [response]}

        def route(state: MessagesState):
            if state["messages"][-1].tool_calls:
                return "tools"
            return END

        builder = StateGraph(MessagesState)

        builder.add_node("llm", llm_node)
        builder.add_node("tools", ToolNode(tools))

        builder.add_edge(START, "llm")
        builder.add_conditional_edges("llm", route)
        builder.add_edge("tools", "llm")

        graph = builder.compile()

        result = await graph.ainvoke(
            {"messages": [HumanMessage(content="查询编号为3的文档信息")]},
            config={"recursion_limit": 20},
        )

        for message in result["messages"]:
            print(type(message).__name__, message.content)

        result = await graph.ainvoke(
            {
                "messages": [
                    HumanMessage(
                        content="检索罗密欧相关文档，根据检索结果生成对罗密欧的描述"
                    )
                ]
            },
            config={"recursion_limit": 20},
        )

        for message in result["messages"]:
            print(type(message).__name__, message.content)


asyncio.run(main())
