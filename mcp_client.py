import asyncio
import sys
from pathlib import Path
from mcp import Client, StdioServerParameters

server = StdioServerParameters(
    command=sys.executable, args=[str(Path(__file__).with_name("mcp_server.py"))]
)
server_path = Path(__file__).with_name("mcp_server.py")

print(sys.executable)
print(server_path)
print(server_path.exists())

server = StdioServerParameters(command=sys.executable, args=[str(server_path)])


async def main():
    async with Client(server) as client:
        tools = await client.list_tools()

        for tool in tools.tools:
            print(tool.name)
            print(tool.description)
            print(tool.input_schema)

        result = await client.call_tool("search_documents", {"query": "RAG"})

        print(result.content)


asyncio.run(main())
