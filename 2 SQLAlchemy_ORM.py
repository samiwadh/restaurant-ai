# the sqlite3 driven connect, query, fetch

import sqlite3

con = sqlite3.connect(":memory:")
con.row_factory = sqlite3.Row  # rows behave like dicts:row["name"] instead of row[1]

con.executescript("""
CREATE TABLE dishes (
    id INTEGER PRIMARY KEY,
    name TEXT UNIQUE NOT NULL,
    price REAL NOT NULL,
    category TEXT NOT NULL
)
""");