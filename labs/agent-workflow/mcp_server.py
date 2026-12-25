"""Local MCP read-only server using the official Python SDK v1."""
import json
from mcp.server.fastmcp import FastMCP
from agent import search
server = FastMCP("ecologica-lab")

@server.tool()
def retrieve_policy(query: str) -> str:
    """Find synthetic cafeteria policy passages; no side effects."""
    return json.dumps(search(query), ensure_ascii=False)

if __name__ == "__main__":
    server.run(transport="stdio")
