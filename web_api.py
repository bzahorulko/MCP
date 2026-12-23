"""Локальний вебзастосунок. Усі розрахунки йдуть через виклики MCP."""
from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.staticfiles import StaticFiles

from mcp_client import ToolError, call, call_once, connect

app = FastAPI(title="Equipment Selection MCP")


@app.get("/api/overview")
async def overview():
    async with connect() as session:
        listing = await call(session, "list_equipment")
        evaluations = [
            await call(session, "evaluate_equipment", {"equipment_id": i["id"]})
            for i in listing["items"]
        ]
    return {**listing, "evaluations": evaluations}


@app.get("/api/compare")
async def compare(first: str, second: str):
    try:
        return await call_once("compare_equipment", {"first_id": first, "second_id": second})
    except ToolError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


app.mount("/", StaticFiles(directory=Path(__file__).parent / "web", html=True))
