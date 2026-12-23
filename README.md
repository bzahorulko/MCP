# Equipment Selection MCP

Навчальний MCP-проєкт: порівняння обладнання (кондиціонери для аудиторії) за ціною, енергоспоживанням, шумом, площею та гарантією.

**Усі дані синтетичні:** моделі, ціни та характеристики вигадані, індекс умовний.

## MCP-інструменти

| Інструмент | Що робить |
|---|---|
| `list_equipment` | повертає перелік моделей |
| `evaluate_equipment` | обчислює індекс 0–100 і витрати за 5 років для однієї моделі |
| `compare_equipment` | порівнює дві моделі |

## Запуск на Windows (PowerShell, Python 3.10+)

```powershell
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe probe.py
.\.venv\Scripts\python.exe agent.py --mode fixture
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
.\.venv\Scripts\python.exe -m uvicorn web_api:app --host 127.0.0.1 --port 8000
```

Дашборд: http://127.0.0.1:8000. Зупинити сервер: Ctrl+C.

## Структура

- `data/equipment.json` – дані, ваги критеріїв і припущення
- `functions.py` – розрахунки
- `schemas.py` – схеми відповідей
- `server.py` – MCP-сервер
- `mcp_client.py` – MCP-клієнт
- `agent.py` – агент; у режимі `fixture` вибір інструмента імітують правила, а виклик MCP справжній
- `probe.py`, `expected.json`, `tests/` – перевірки
- `web_api.py`, `web/` – вебінтерфейс

## Публічна версія

GitHub Pages не запускає Python, тому публічна сторінка виконує ті самі формули на JavaScript (`web/calc.js`). Локальна версія рахує через справжні виклики MCP.
