"""Перевірка MCP: порівнює справжні відповіді сервера з expected.json."""
import asyncio
import json
import sys
from pathlib import Path

from mcp_client import call, connect

sys.stdout.reconfigure(encoding="utf-8")
EXPECTED = json.loads((Path(__file__).parent / "expected.json").read_text(encoding="utf-8"))


async def main() -> int:
    calls = 0
    async with connect() as session:
        tools = sorted(t.name for t in (await session.list_tools()).tools)
        ok = tools == EXPECTED["tools"]
        print("tools/list:", ", ".join(tools))

        items = (await call(session, "list_equipment"))["items"]
        calls += 1
        ok &= [i["id"] for i in items] == list(EXPECTED["index"])

        for equipment_id, index in EXPECTED["index"].items():
            result = await call(session, "evaluate_equipment", {"equipment_id": equipment_id})
            calls += 1
            ok &= result["index"] == index
            print(f"  {equipment_id:7} індекс {result['index']:5} (очікувано {index})")

        for pair in EXPECTED["comparisons"]:
            result = await call(
                session, "compare_equipment", {"first_id": pair["first"], "second_id": pair["second"]}
            )
            calls += 1
            ok &= all(result[k] == v for k, v in pair.items())
            print(f"  {pair['first']} vs {pair['second']}: індекс {result['index_difference']:+}")

    print(f"{'PASS' if ok else 'FAIL'}: {len(tools)} MCP-інструменти, {calls} викликів")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(asyncio.run(main()))
