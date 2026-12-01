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
