
# — Connect and create tables
#
# Configured SQLAlchemy to connect our application to SQLite.
# Created the database engine using restaurant.db.
# Configured SessionLocal to manage database sessions.
# Imported Base from models.py to access our ORM models.
# Added init_db() to create database tables using:
# Base.metadata.create_all(engine)
#
# Fixed the model filename from model.py to models.py
# and corrected the Order / OrderItem relationship.
#
# Found: restaurant.db exists in the project root (32 KB).
# Note: SQLite practice code in models.py runs during import,
# so its printed output does not confirm SQLAlchemy table creation.


from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from app.models import Base

DATABASE_URL = "sqlite:///restaurant.db"
# PostgreSQL later: "postgresql+psycopg://user:password@localhost:5432/restaurant"
engine = create_engine(DATABASE_URL, echo=False)   # echo=True prints every SQL query
SessionLocal = sessionmaker(bind=engine)
def init_db() -> None:
    Base.metadata.create_all(engine)               
# CREATE TABLE IF NOT EXISTS ...



from app.db import SessionLocal, init_db
from app.models import Dish, Order, OrderItem
init_db()
with SessionLocal() as session:
    session.add_all([
        Dish(name="Margherita", category="Pizza", price=8.5, cost=2.1, 
allergens="gluten,milk"),
        Dish(name="Carbonara",  category="Pasta", price=12.0, cost=3.0, 
allergens="gluten,egg,milk"),
        Dish(name="Insalata",   category="Salad", price=7.0, cost=1.9, 
allergens="gluten,milk")
    ])
    session.commit()
    # an order with its items in one go (cascade saves the items too)

    order = Order(table_number=4, items=[
        OrderItem(dish_id=1, quantity=2),
        OrderItem(dish_id=3, quantity=1),
        ])
    session.add(order)
    session.commit()
    print(order.id)           # the id is filled in after commit
