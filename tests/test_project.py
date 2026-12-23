import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(ROOT))

import functions  # noqa: E402
from agent import choose_tool  # noqa: E402
from mcp_client import ToolError, call, call_once, connect  # noqa: E402

EXPECTED = json.loads((ROOT / "expected.json").read_text(encoding="utf-8"))
IDS = list(EXPECTED["index"])


class FunctionTests(unittest.TestCase):
    def test_weights_sum_to_one(self):
        weights = [c["weight"] for c in functions.load_data()["criteria"].values()]
        self.assertAlmostEqual(sum(weights), 1.0)

    def test_index_matches_expected(self):
        for equipment_id, index in EXPECTED["index"].items():
            self.assertEqual(functions.evaluate_item(equipment_id)["index"], index)

    def test_total_cost(self):
        # 24000 + 980 * 5 грн * 5 років
        self.assertEqual(functions.evaluate_item("BASE")["total_cost_uah"], 48500)

    def test_comparison_is_symmetric(self):
        ab = functions.compare_items("ECO", "BASE")
        ba = functions.compare_items("BASE", "ECO")
        self.assertEqual(ab["index_difference"], -ba["index_difference"])
        self.assertEqual(ab["higher_index"], ba["higher_index"])

    def test_id_is_case_insensitive(self):
        self.assertEqual(functions.evaluate_item(" eco ")["id"], "ECO")

    def test_unknown_id(self):
        with self.assertRaises(ValueError):
            functions.evaluate_item("NOPE")

    def test_same_item_comparison(self):
        with self.assertRaises(ValueError):
            functions.compare_items("ECO", "eco")


class AgentTests(unittest.TestCase):
    def test_tool_choice(self):
        self.assertEqual(choose_tool("Порівняй ECO і BASE", IDS)[0], "compare_equipment")
        self.assertEqual(choose_tool("Оціни SILENT", IDS)[0], "evaluate_equipment")
        self.assertEqual(choose_tool("Що є в переліку?", IDS)[0], "list_equipment")


class McpTests(unittest.IsolatedAsyncioTestCase):
    async def test_tools_list(self):
        async with connect() as session:
            tools = sorted(t.name for t in (await session.list_tools()).tools)
        self.assertEqual(tools, EXPECTED["tools"])

    async def test_real_call(self):
        async with connect() as session:
            result = await call(session, "evaluate_equipment", {"equipment_id": "ECO"})
        self.assertEqual(result["index"], EXPECTED["index"]["ECO"])

    async def test_error_is_reported(self):
        with self.assertRaises(ToolError):
            await call_once("evaluate_equipment", {"equipment_id": "NOPE"})


if __name__ == "__main__":
    unittest.main()
