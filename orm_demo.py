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
    dish = session.get(Dish, 2)
    dish.price = 9.0
    session.commit()
    print("updated price:", dish.name, dish.price)
    dish = session.get(Dish, 3)
    dish.is_active = False          # hide from the menu, keep the history
    session.commit()

    active = session.scalars(select(Dish).where(Dish.is_active == True)).all()
    print("On the menu:", [d.name for d in active])

    order = session.get(Order, 1)
    for item in order.items:
        print(item.quantity, "x", item.dish.name)   # Insalata still appears here