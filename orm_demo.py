## 
from sqlalchemy import select
from app.db import SessionLocal, init_db
from app.models import Dish, Order, OrderItem

init_db()
with SessionLocal() as session:
    already_seeded = session.scalar(select(Dish).limit(1)) is not None
    if not already_seeded:
        session.add_all([
            Dish(name="Margherita", category="Pizza", price=8.5, cost=2.1, allergens="gluten,milk"),
            Dish(name="Carbonara",  category="Pasta", price=12.0, cost=3.0, allergens="gluten,egg,milk"),
            Dish(name="Insalata",   category="Salad", price=7.0, cost=1.9, allergens=""),
        ])
        session.commit()
        print("seeded dishes")
    else:
        print("dishes already exist, skipping seed")

    order = Order(table_number=4, items=[
        OrderItem(dish_id=1, quantity=2),
        OrderItem(dish_id=3, quantity=1),
    ])
    session.add(order)
    session.commit()
    print("new order id:", order.id)
    
    
    
    
    
    
            
        #Read SELECT
        
from sqlalchemy import select
        
with SessionLocal() as session:
    dish = session.get(Dish, 1)         #by primary key
    print(dish.name, dish.price)
    stmt = select(Dish).where(Dish.price < 10).order_by(Dish.price.desc())
    for d in session.scalars(stmt):                 # scalars() -> objects
        print(d.name, d.price)
    pizza = session.scalars(select(Dish).where(Dish.category == "Pizza")).all()
    first = session.scalars(select(Dish).where(Dish.name == "Sushi")).first()   # None
    
    
    
# update and delete

with SessionLocal() as session:
    dish = session.get(Dish, 1) # -> SELECT * FROM dishes WHERE id=1
    dish.price = 9.0 # just change the attribute
    session.commit() # -> UPDATE dishes SET price=9.0 WHERE id=1
    print("updated price:", dish.name, dish.price)
    
    # dish = session.delete(Dish, 3) # -> DELETE FROM dishes WHERE id=3
    session.commit()



    # Relationships: navigate instead of joining
with SessionLocal() as session:
    order = session.get(Order, 1)
    for item in order.items:                         
        print(item.quantity, "x", item.dish.name, "=", item.quantity * item.dish.price)
        
        
# Aggregations and joins

from sqlalchemy import func
# SQLAlchemy runs the JOIN for you
with SessionLocal() as session:
    stmt = (
        select(Dish.name,
               func.sum(OrderItem.quantity).label("units"),
               func.sum(OrderItem.quantity * Dish.price).label("revenue"))
        .join(OrderItem, OrderItem.dish_id == Dish.id)
        .group_by(Dish.id)
        .order_by(func.sum(OrderItem.quantity).desc())
        .limit(5)
        )
    for name, units, revenue in session.execute(stmt):     
    # execute() -> rows (tuples)
        print(name, units, revenue)
        
        
    #  The N+1 problem and eager loading
# Looping over 100 orders and reading order.items  runs 1 query for the orders + 100 queries for the
#items. This is the famous N + 1 problem, and it makes APIs slow. Load related rows in advance:
    
from sqlalchemy.orm import selectinload
stmt = select(Order).options(selectinload(Order.items).selectinload(OrderItem.dish))
orders = session.scalars(stmt).all()

## Interviewers love this question. Answer: “I check the SQL with echo =true and fix N+1 with selectinload or a join.ˮ


# Transactions and rollback

def place_order(table_number: int, lines: list[tuple[int, int]]) -> int:
    """lines = [(dish_id, quantity), ...]. Saves everything or nothing."""
    with SessionLocal() as session:
        try:
            order = Order(table_number=table_number,items=[OrderItem(dish_id=d, quantity=q) for d, q in lines])
            session.add(order)
            session.commit()
            return order.id
        except Exception:
            session.rollback()      # undo everything from this session
            raise
        
        
## Complex reports (window functions, CTEs) are often clearer in SQL. SQLAlchemy runs raw SQL safely
# with named parameters:


from sqlalchemy import text
with SessionLocal() as session:
    rows = session.execute(text("""select name ,price from dishes 
                                where category=:cat order by price"""), {"cat": "Pizza"}).all()