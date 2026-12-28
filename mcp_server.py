from mcp.server import MCPServer

mcp = MCPServer("RAG Server")


@mcp.tool()
def search_documents(query: str) -> str:
    """根据关键词检索文档。"""
    return f"检索到了与 {query} 相关的文档"


@mcp.tool()
def get_document(document_id: int) -> str:
    """根据文档id检索文档"""
    return f"检索到了document_id为{document_id}的文档"


if __name__ == "__main__":
    mcp.run(transport="streamable-http", host="127.0.0.1", port=8002)
