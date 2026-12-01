name = "Margherita"        
price = 8.5                
quantity = 2               
# str
# float
# int
vegetarian = True          
# bool
note = None                
# "no value"
print(type(name), type(price), type(quantity), type(vegetarian), type(note))
print(price * quantity)



dish = "carbonara" 
price = 12
print(f"{dish.title()} costs EUR {price:.2f}")
print(dish.upper(), len(dish), dish.replace("a", "@"))
print("gluten,milk".split(","))
print(", ".join(["gluten", "milk"]))
print("  extra spaces  ".strip())
print("  extra spaces  ".lstrip())
print("  extra spaces  ".rstrip())
print("  extra spaces  ".strip().upper())
print("  extra spaces  ".strip().replace(" ", "_"))

# List
menu = ["Margherita", "Carbonara", "Bolognese"]
print(menu)
print(menu[0])
print(menu[-1])
print(len(menu))

##dictionary in to list ##
"/n "
menu = [    {"name": "Margherita", "price": 8.5, "category": "Pizza", "allergens": ["gluten", 
"milk"]},
{"name": "Carbonara",  "price": 12.0, "category": "Pasta", "allergens": ["gluten", 
"egg", "milk"]},
{"name": "Insalata",   "price": 7.0, "category": "Salad", "allergens": []},
]
print(menu[0]["name"])              
# first dish's name
print(len(menu))                    
# number of dishes
menu.append({"name": "Tiramisu", "price": 6.0, "category": "Dessert",
"allergens": ["egg", "milk", "gluten"]})
print([d["name"] for d in menu])    
# all names
all_allergens = set()
for d in menu:
    all_allergens.update(d["allergens"])
print(sorted(all_allergens))


for dish in menu:
    if dish["price"] > 10:
        label = "premium"
    elif dish["price"] > 7:
        label = "standard"  
    else:
        label = "economical"
    print(f"{dish['name']:<12} {label}")
    
    
def dishes_without(menu: list[dict], allergen: str) -> list[str]:
    """Return the names of dishes that do NOT contain the allergen."""
    return [d["name"] for d in menu if allergen not in d["allergens"]]

def price_with_vat(price: float, vat: float = 0.10) -> float:
    return round(price * (1 + vat), 2)

print(dishes_without(menu, "gluten"))
print(price_with_vat(8.5))            
# default VAT 10%
print(price_with_vat(8.5, vat=0.22))  # keyword argument

"1.6 Comprehensions, sorting, enumerate ,zip"
cheap = [d["name"] for d in menu if d["price"] < 10]
price_by_name = {d["name"]: d["price"] for d in menu}
print(cheap)
print(price_by_name)

by_price = sorted(menu, key=lambda d: d["price"], reverse=True)
for i, d in enumerate(by_price, start=1):
    print(i, d["name"], d["price"])

names = ["A", "B"]; prices = [5, 7]
print(list(zip(names, prices)))



#Backend code must never crash on bad input. It catches the error and returns a clear message.
def get_price(menu: list[dict], name: str) -> float:
    for d in menu:
        if d["name"].lower() == name.lower():
            return d["price"]
    raise ValueError(f"Dish '{name}' not found")
try:
    print(get_price(menu, "carbonara")) 
    print(get_price(menu, "sushi"))
except ValueError as e:
    print("Error:", e)
finally:
    print("done")
    
    
    
# import json file 
import json
from pathlib import Path
from tracemalloc import start
path = Path("menu.json")
path.write_text(json.dumps(menu, indent=2))      
# save
loaded = json.loads(path.read_text())            
# load
print(type(loaded), len(loaded), loaded[1]["name"])
print(json.dumps(loaded[0]))



from dataclasses import dataclass, field

@dataclass
class Dish:
    name: str
    price: float
    category: str
    allergens: list[str] = field(default_factory=list)
    
    def contains(self, allergen: str) -> bool:
        return allergen in self.allergens
    def discounted(self, pct: float) -> float:
        return round(self.price * (1 - pct), 2)
    
d = Dish("Margherita", 8.5, "Pizza", ["gluten", "milk"])
print(d)
print(d.contains("milk"), d.discounted(0.2))
dishes = [Dish(**row) for row in menu] # dicts -> objects      
print(dishes[1].name, dishes[1].price)



from pydantic import BaseModel, Field, ValidationError
class DishIn(BaseModel):
    name: str = Field(min_length=2, max_length=50)
    price: float = Field(gt=0, le=200)
    category: str
    allergens: list[str] = []
ok = DishIn(name="Lasagna", price="11.5", category="Pasta")   # "11.5" converted to float
print(ok)
print(ok.model_dump())          
# -> dict
print(ok.model_dump_json())     
# -> JSON text
try:
    DishIn(name="X", price=-3, category="Pasta")
except ValidationError as e:
    for err in e.errors():
        print(err["loc"], err["msg"])
        
        
        
        
        
        
        

import time
from functools import wraps
def timed(func):
    @wraps(func)
    def wrapper(*args, **kwargs):
        start = time.perf_counter()
        result = func(*args, **kwargs)
        print(f"{func.__name__} took {time.perf_counter() - start:.4f}s")
        return result
    return wrapper
@timed
def slow_sum(n: int) -> int:
    return sum(range(n))
print(slow_sum(1_000_000))

# a "registering" decorator, like FastAPI's router

ROUTES = {}

def route(path):
    def register(func):
        ROUTES[path] = func
    return register
@route("/hello")
def hello():
    return {"msg": "hi"}
print(ROUTES["/hello"]())


from contextlib import contextmanager
@contextmanager
def fake_db_session():
    print("open session")
    try:
        yield {"connected": True}
    finally:
        print("close session")
with fake_db_session() as s:
    print("using", s)
def batches(items, size):
    for i in range(0, len(items), size):
        yield items[i:i + size]
for b in batches(list(range(7)), 3):
    print(b)
    

import asyncio 
async def call_llm(question: str, seconds: float) -> str:
    await asyncio.sleep(seconds)          # pretend network call
    return f"answer to {question!r}"
async def main():
    start = time.perf_counter()
    answers = await asyncio.gather(
        call_llm("q1", 0.3), call_llm("q2", 0.3), call_llm("q3", 0.3)
        )
    print(answers)
    print(f"total {time.perf_counter() - start:.1f}s (not 0.9s)")

asyncio.run(main())

import logging, os
logging.basicConfig(level=logging.INFO, format="%(levelname)s | %(name)s | %(message)s")
log = logging.getLogger("restaurant")
log.info("Loaded %d dishes", len(menu))
log.warning("Dish %s has no allergens listed", "Insalata")
os.environ["APP_ENV"] = "development"            
print(os.getenv("APP_ENV"), os.getenv("MISSING_KEY", "default-value"))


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




