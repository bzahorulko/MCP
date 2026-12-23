"""Розрахунки. Цей модуль нічого не знає про MCP чи веб."""
import json
from pathlib import Path

DATA_FILE = Path(__file__).parent / "data" / "equipment.json"


def load_data() -> dict:
    return json.loads(DATA_FILE.read_text(encoding="utf-8"))


def find_item(data: dict, equipment_id: str) -> dict:
    wanted = equipment_id.strip().upper()
    for item in data["equipment"]:
        if item["id"] == wanted:
            return item
    known = ", ".join(i["id"] for i in data["equipment"])
    raise ValueError(f"Невідоме обладнання '{equipment_id}'. Доступні: {known}")


def total_cost(data: dict, item: dict) -> float:
    """Вартість володіння: ціна + електроенергія за розрахунковий період."""
    a = data["assumptions"]
    return item["price_uah"] + item["energy_kwh_year"] * a["tariff_uah_per_kwh"] * a["years"]


def score_item(data: dict, item: dict) -> dict:
    """Індекс 0–100: зважена сума показників, нормованих між найгіршим і найкращим."""
    parts = {}
    for key, rule in data["criteria"].items():
        values = [i[key] for i in data["equipment"]]
        low, high = min(values), max(values)
        if high == low:
            norm = 1.0
        elif rule["better"] == "max":
            norm = (item[key] - low) / (high - low)
        else:
            norm = (high - item[key]) / (high - low)
        parts[key] = norm * rule["weight"] * 100
    return {"index": sum(parts.values()), "contributions": parts}


def list_items() -> dict:
    data = load_data()
    return {
        "note": data["note"],
        "category": data["category"],
        "items": data["equipment"],
    }


def evaluate_item(equipment_id: str) -> dict:
    data = load_data()
    item = find_item(data, equipment_id)
    score = score_item(data, item)
    return {
        "id": item["id"],
        "name": item["name"],
        "index": round(score["index"], 1),
        "contributions": {k: round(v, 1) for k, v in score["contributions"].items()},
        "total_cost_uah": round(total_cost(data, item)),
        "years": data["assumptions"]["years"],
    }


def compare_items(first_id: str, second_id: str) -> dict:
    data = load_data()
    a, b = find_item(data, first_id), find_item(data, second_id)
    if a["id"] == b["id"]:
        raise ValueError("Для порівняння потрібні дві різні моделі")
    ia, ib = score_item(data, a)["index"], score_item(data, b)["index"]
    winner = "TIE" if abs(ia - ib) < 1e-9 else (a["id"] if ia > ib else b["id"])
    return {
        "first": a["id"],
        "second": b["id"],
        "differences": {k: a[k] - b[k] for k in data["criteria"]},
        "total_cost_difference_uah": round(total_cost(data, a) - total_cost(data, b)),
        "index_difference": round(ia - ib, 1),
        "higher_index": winner,
    }
