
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


