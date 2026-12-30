import asyncio, os
from langchain.mcp import MCPAdapter
from langgraph.graph import StateGraph, MessagesState, START, END
from langgraph.prebuilt import ToolNode
from langchain_core.messages import HumanMessage, SystemMessage, AIMessage, ToolMessage
from langchain_openai import ChatOpenAI
from dotenv import load_dotenv
from skill_loader import select_skill, load_skill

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
            print("---------- LLM INPUT ----------")

            for msg in state["messages"]:
                print(type(msg).__name__, "id:", msg.id)

                if isinstance(msg, AIMessage):
                    print("tool_calls:", msg.tool_calls)
                    print("invalid_tool_calls:", msg.invalid_tool_calls)

                elif isinstance(msg, ToolMessage):
                    print("tool_call_id:", msg.tool_call_id)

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

        query = "分析三篇RAG相关论文"

        skill_name = await select_skill(model, query)

        messages = [SystemMessage(content="你是一个研究助手。")]

        if skill_name is not None:
            instructions = load_skill(skill_name)

            messages.append(SystemMessage(content=instructions))

        messages.append(HumanMessage(content=query))

        print("Selected skill:", skill_name)

        result = await graph.ainvoke(
            {"messages": messages}, config={"recursion_limit": 20}
        )

        for message in result["messages"]:
            print(type(message).__name__, message.content)

            if isinstance(message, AIMessage):
                print("tool_calls:", message.tool_calls)
        # result = await graph.ainvoke(
        #     {
        #         "messages": [
        #             HumanMessage(
        #                 content="检索罗密欧相关文档，根据检索结果生成对罗密欧的描述"
        #             )
        #         ]
        #     },
        #     config={"recursion_limit": 20},
        # )

        # for message in result["messages"]:
        #     print(type(message).__name__, message.content)

        #     if isinstance(message, AIMessage):
        #         print("tool_calls:", message.tool_calls)


asyncio.run(main())
