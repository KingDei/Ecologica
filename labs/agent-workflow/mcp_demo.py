"""Real MCP stdio client and protocol round trip."""
import asyncio
import json
import sys
from pathlib import Path
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

async def retrieve(query):
    params = StdioServerParameters(command=sys.executable, args=[str(Path(__file__).with_name("mcp_server.py"))])
    async with stdio_client(params) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()
            tools = await session.list_tools()
            assert "retrieve_policy" in [tool.name for tool in tools.tools]
            result = await session.call_tool("retrieve_policy", {"query": query})
            if result.isError:
                raise RuntimeError("MCP tool returned an error")
            return json.loads(result.content[0].text)

if __name__ == "__main__":
    print(json.dumps(asyncio.run(retrieve("política de residuos")), ensure_ascii=False))
