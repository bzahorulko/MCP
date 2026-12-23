"""Схеми відповідей MCP-інструментів."""
from pydantic import BaseModel


class Equipment(BaseModel):
    id: str
    name: str
    price_uah: int
    energy_kwh_year: int
    noise_db: int
    area_m2: int
    warranty_years: int


class EquipmentList(BaseModel):
    note: str
    category: str
    items: list[Equipment]


class Evaluation(BaseModel):
    id: str
    name: str
    index: float
    contributions: dict[str, float]
    total_cost_uah: int
    years: int


class Comparison(BaseModel):
    first: str
    second: str
    differences: dict[str, int]
    total_cost_difference_uah: int
    index_difference: float
    higher_index: str
