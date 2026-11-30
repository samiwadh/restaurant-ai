import json
import logging
from pathlib import Path

from pydantic import BaseModel, Field

logging.basicConfig(level=logging.INFO, format="%(levelname)s | %(message)s")
log = logging.getLogger(__name__)


class Dish(BaseModel):
    name: str = Field(min_length=2)
    price: float = Field(gt=0)
    category: str
    allergens: list[str] = []


def load_menu(path: str = "menu.json") -> list[Dish]:
    rows = json.loads(Path(path).read_text())
    dishes = [Dish(**r) for r in rows]
    log.info("Loaded %d dishes", len(dishes))
    return dishes


def dishes_without(dishes: list[Dish], allergen: str) -> list[str]:
    return [d.name for d in dishes if allergen.lower() not in d.allergens]


def average_price_by_category(dishes: list[Dish]) -> dict[str, float]:
    totals: dict[str, list[float]] = {}
    for d in dishes:
        totals.setdefault(d.category, []).append(d.price)
    return {c: round(sum(p) / len(p), 2) for c, p in totals.items()}


def most_expensive(dishes: list[Dish], n: int = 3) -> list[Dish]:
    """Return the n most expensive dishes, highest price first."""
    return sorted(dishes, key=lambda d: d.price, reverse=True)[:n]


if __name__ == "__main__":
    menu = load_menu()
    print("No gluten:", dishes_without(menu, "gluten"))
    print("Avg price:", average_price_by_category(menu))
    print("Top 3:", [(d.name, d.price) for d in most_expensive(menu)])
    
    
# Write a dict comprehension that maps each category to the number of dishes in it.
# Example usage:
# category_counts = {c: len([d for d in menu if d.category == c]) for c in set(d.category for d in menu)}

menu = [
    {"name": "Margherita", "category": "Pizza"},
    {"name": "Diavola",    "category": "Pizza"},
    {"name": "Carbonara",  "category": "Pasta"},
    {"name": "Tiramisu",   "category": "Dessert"},
]

categories = {d["category"] for d in menu}          # set of unique categories
counts = {c: sum(1 for d in menu if d["category"] == c) for c in categories}
print(counts)    # {'Pizza': 2, 'Pasta': 1, 'Dessert': 1}  (order may differ)



### Use Pydantic for any data that comes from outside your code: users, 
# API requests, LLM output, files. 
# Use a dataclass for internal data you create and trust yourself.

from dataclasses import dataclass
from pydantic import BaseModel, Field

@dataclass
class DishDC:
    price: float

class DishPD(BaseModel):
    price: float = Field(gt=0)

print(DishDC(price="abc"))        # DishDC(price='abc')  <- no error, bad data gets in
## DishPD(price="abc")               # ValidationError: not a valid number



##You call three LLM requests that each take 2 seconds. Roughly how long do they take with
##asyncio.gather , and why?

import asyncio, time

async def llm(q):
    await asyncio.sleep(2)        # pretend the server takes 2 seconds
    return f"answer {q}"

async def main():
    t = time.perf_counter()
    await asyncio.gather(llm(1), llm(2), llm(3))
    print(f"{time.perf_counter() - t:.1f}s")    # 2.0s

asyncio.run(main())




