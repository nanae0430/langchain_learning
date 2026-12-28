import httpx
from mcp.server import MCPServer
import os
from dotenv import load_dotenv

load_dotenv()

token = os.getenv("RAG_ACCESS_TOKEN")

mcp = MCPServer("RAG Server")

BASE_URL = "http://127.0.0.1:8001"


@mcp.tool()
async def search_documents(query: str, top_k: int = 5) -> dict:
    """根据用户问题检索相关文档片段。"""

    async with httpx.AsyncClient(timeout=30) as client:
        response = await client.get(
            f"{BASE_URL}/search", params={"query": query, "top_k": top_k}
        )

        response.raise_for_status()
        return response.json()


@mcp.tool()
async def get_document(doc_id: int) -> dict:
    """根据doc_id检索相关文档片段。"""

    async with httpx.AsyncClient(timeout=30) as client:
        response = await client.get(
            f"{BASE_URL}/get" + "/{doc_id}",
            params={"doc_id": doc_id},
            headers={"Authorization": f"Bearer {token}"},
        )

        response.raise_for_status()
        return response.json()


if __name__ == "__main__":
    mcp.run(transport="streamable-http", port=8002)
