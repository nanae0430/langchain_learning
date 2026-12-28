from mcp.server import MCPServer

mcp = MCPServer("RAG Server")


@mcp.tools()
def search_documents(query: str) -> str:
    """根据关键词检索文档。"""
    return f"检索到了与 {query} 相关的文档"


if __name__ == "__main__":
    mcp.run(transport="stdio")
