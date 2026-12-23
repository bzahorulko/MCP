"""MCP-клієнт: запускає server.py окремим процесом і викликає інструменти."""
import sys
from contextlib import asynccontextmanager
from pathlib import Path

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

ROOT = Path(__file__).parent


class ToolError(Exception):
    """Інструмент повернув помилку."""


@asynccontextmanager
async def connect():
    params = StdioServerParameters(
        command=sys.executable, args=[str(ROOT / "server.py")], cwd=str(ROOT)
    )
    async with stdio_client(params) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()
            yield session


async def call(session: ClientSession, name: str, arguments: dict | None = None) -> dict:
    result = await session.call_tool(name, arguments or {})
    if result.isError:
        raise ToolError(result.content[0].text if result.content else "Помилка інструмента")
    return result.structuredContent


async def call_once(name: str, arguments: dict | None = None) -> dict:
    error = None
    async with connect() as session:
        try:
            return await call(session, name, arguments)
        except ToolError as exc:
            error = exc
    raise error
