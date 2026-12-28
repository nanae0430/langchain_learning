import asyncio
from mcp import Client


async def main():
    async with Client("http://127.0.0.1:8002/mcp") as client:
        tools = await client.list_tools()

        for tool in tools.tools:
            print(tool.name)

        result = await client.call_tool("search_documents", {"query": "RAG"})
        result = await client.call_tool("get_document", {"doc_id": 3})
        print(result.content)


asyncio.run(main())
