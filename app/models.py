
# the sqlite3 driven connect, query, fetch

import sqlite3

con = sqlite3.connect(":memory:")
con.row_factory = sqlite3.Row  # rows behave like dicts:row["name"] instead of row[1]


import sqlite3
con = sqlite3.connect(":memory:")
con.row_factory = sqlite3.Row            
# rows behave like dicts: row["name"]
con.executescript("""
CREATE TABLE dishes (id INTEGER PRIMARY KEY, name TEXT UNIQUE NOT NULL,
category TEXT NOT NULL, price REAL NOT NULL);
INSERT INTO dishes (name, category, price) VALUES
('Margherita','Pizza',8.5), ('Carbonara','Pasta',12), ('Insalata','Salad',7);
""")
rows = con.execute("SELECT * FROM dishes ORDER BY price").fetchall() ## fetchall() returns a list all row 
for r in rows:
    print(r["id"], r["name"], r["price"])
    
one = con.execute("SELECT name FROM dishes WHERE id = 2").fetchone() ## fetchone() returns a single row or none
print(dict(one))

##fethmany() returns an iterator of rows, which can be used in a for loop


#  Parameters and SQL injection very important to use parameters instead of string formatting to avoid SQL injection attacks

## Never build SQL by putting user input into the string. Use ? placeholders (or :name )
## the driver sends the value separately, so it can never be run as SQL.


user_input = "x' OR '1'='1"        
# what an attacker types in a search box
unsafe_sql = f"SELECT name FROM dishes WHERE name = '{user_input}'"
print("UNSAFE:", len(con.execute(unsafe_sql).fetchall()), "rows  <- returns EVERY dish")
safe = con.execute("SELECT name FROM dishes WHERE name = ?", (user_input,)).fetchall()
print("SAFE:  ", len(safe), "rows")
con.execute("INSERT INTO dishes (name, category, price) VALUES (:n, :c, :p)",
{"n": "Tiramisu", "c": "Dessert", "p": 6.0})
con.commit()
print(con.execute("SELECT COUNT(*) FROM dishes").fetchone()[0], "dishes")

# The same rule applies when an LLM generates values for a query: always pass them as parameters.


# Insert many rows and handle errors
new_dishes = [("Diavola", "Pizza", 10.0), ("Sorbetto", "Dessert", 5.0), ("Margherita", 
"Pizza", 9.0)]
try:
    with con:   # transaction: all or nothing
        con.executemany("INSERT INTO dishes (name, category, price) VALUES (?, ?, ?)", new_dishes)
except sqlite3.IntegrityError as e:
    print("Not inserted:", e)
print(con.execute("SELECT COUNT(*) FROM dishes").fetchone()[0], "dishes (unchanged)")


## The third row broke the protecting you.UNIQUE rule, so none of the three rows was saved. That is the transaction


########################## Now working with the ORM SQLAlchemy




from datetime import datetime, timezone
from sqlalchemy import ForeignKey, String
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship
class Base(DeclarativeBase):
    pass

class Dish(Base):
    __tablename__ = "dishes"
    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(80), unique=True)
    category: Mapped[str] = mapped_column(String(40), index=True)
    price: Mapped[float]
    cost: Mapped[float | None]                    
    allergens: Mapped[str] = mapped_column(default="")
    items: Mapped[list["OrderItem"]] = relationship(back_populates="dish")
    def __repr__(self) -> str:
        return f"Dish({self.name!r}, {self.price})"
    
class Order(Base):
    __tablename__ = "orders"
    
    id: Mapped[int] = mapped_column(primary_key=True)
    table_number: Mapped[int]
    created_at: Mapped[datetime] = mapped_column(default=lambda: 
datetime.now(timezone.utc))
    items: Mapped[list["OrderItem"]] = relationship(
        back_populates="order", cascade="all, delete-orphan")
    
class OrderItem(Base):
    __tablename__ = "order_items"
# "| None" = column can be NULL
    
    id: Mapped[int] = mapped_column(primary_key=True)
    order_id: Mapped[int] = mapped_column(ForeignKey("orders.id"), index=True)
    dish_id: Mapped[int] = mapped_column(ForeignKey("dishes.id"), index=True)
    quantity: Mapped[int] = mapped_column(default=1)
    order: Mapped["Order"] = relationship(back_populates="items")
    dish: Mapped["Dish"] = relationship(back_populates="items")
    