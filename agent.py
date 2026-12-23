"""Агент без хмарного API.

demo    – прямі виклики всіх трьох інструментів;
fixture – вибір інструмента імітують прості правила (це НЕ мовна модель),
          але сам виклик MCP справжній.
"""
import argparse
import asyncio
import json
import re
import sys

from mcp_client import call, connect

sys.stdout.reconfigure(encoding="utf-8")


def choose_tool(question: str, known_ids: list[str]) -> tuple[str, dict]:
    words = re.findall(r"[A-Z]+", question.upper())
    ids = list(dict.fromkeys(w for w in words if w in known_ids))
    if len(ids) >= 2:
        return "compare_equipment", {"first_id": ids[0], "second_id": ids[1]}
    if len(ids) == 1:
        return "evaluate_equipment", {"equipment_id": ids[0]}
    return "list_equipment", {}


def show(title: str, value) -> None:
    print(f"\n[{title}]")
    print(json.dumps(value, ensure_ascii=False, indent=2))


async def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--mode", choices=["demo", "fixture"], default="demo")
    parser.add_argument("--question", default="Порівняй ECO і BASE")
    args = parser.parse_args()

    async with connect() as session:
        tools = [t.name for t in (await session.list_tools()).tools]
        show("tools/list", tools)

        if args.mode == "demo":
            plan = [
                ("list_equipment", {}),
                ("evaluate_equipment", {"equipment_id": "ECO"}),
                ("compare_equipment", {"first_id": "ECO", "second_id": "BASE"}),
            ]
        else:
            items = (await call(session, "list_equipment"))["items"]
            print(f"\nЗапитання: {args.question}")
            plan = [choose_tool(args.question, [i["id"] for i in items])]
            print("Вибір інструмента імітовано правилами; виклик MCP справжній.")

        for name, arguments in plan:
            show("tools/call", {"name": name, "arguments": arguments})
            show("результат", await call(session, name, arguments))


if __name__ == "__main__":
    asyncio.run(main())
