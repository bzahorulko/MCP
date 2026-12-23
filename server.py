"""MCP-сервер: три інструменти для вибору обладнання (транспорт stdio)."""
from mcp.server.fastmcp import FastMCP

import functions
from schemas import Comparison, EquipmentList, Evaluation

mcp = FastMCP("Equipment Selection MCP", log_level="WARNING")


@mcp.tool()
def list_equipment() -> EquipmentList:
    """Повертає перелік обладнання з характеристиками."""
    return EquipmentList(**functions.list_items())


@mcp.tool()
def evaluate_equipment(equipment_id: str) -> Evaluation:
    """Обчислює індекс 0–100 і вартість володіння для однієї моделі."""
    return Evaluation(**functions.evaluate_item(equipment_id))


@mcp.tool()
def compare_equipment(first_id: str, second_id: str) -> Comparison:
    """Порівнює дві моделі: різниця показників, вартості та індексу."""
    return Comparison(**functions.compare_items(first_id, second_id))


if __name__ == "__main__":
    mcp.run()
