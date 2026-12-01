
import sqlite3

# Connect to an in-memory database
con = sqlite3.connect(":memory:")

# Enable foreign key constraints
con.execute("PRAGMA foreign_keys = ON")

def q(sql, params=()):
    """Run a query and print the result."""
    cur = con.execute(sql, params)

    if cur.description:
        cols = [c[0] for c in cur.description]
        rows = cur.fetchall()

        print(" | ".join(cols))
        print("-" * 50)

        for row in rows:
            print(" | ".join(str(x) for x in row))

# Create database tables
con.executescript("""
CREATE TABLE dishes (
    id INTEGER PRIMARY KEY,
    name TEXT NOT NULL UNIQUE,
    category TEXT NOT NULL,
    price REAL NOT NULL CHECK (price > 0),
    cost REAL,
    allergens TEXT DEFAULT ''
);

CREATE TABLE orders (
    id INTEGER PRIMARY KEY,
    table_number INTEGER NOT NULL,
    created_at TEXT
);

CREATE TABLE order_items (
    id INTEGER PRIMARY KEY,
    order_id INTEGER NOT NULL REFERENCES orders(id),
    dish_id INTEGER NOT NULL REFERENCES dishes(id),
    quantity INTEGER NOT NULL DEFAULT 1 CHECK (quantity > 0)
);
""")

print("Tables created successfully!")

# Display tables
q("SELECT name FROM sqlite_master WHERE type='table'")



con.executescript(
"""
INSERT INTO dishes (name, category, price, cost, allergens) VALUES
('Margherita', 'Pizza', 8.5, 2.1, 'gluten,milk'),
('Diavola', 'Pizza', 10.0, 2.8, 'gluten,milk'),
('Carbonara', 'Pasta', 12.0, 3.0, 'gluten,egg,milk'),
('Arrabbiata', 'Pasta', 9.5, 1.6, 'gluten'),
('Insalata', 'Salad', 7.0, 1.9, ''),
('Tiramisu', 'Dessert', 6.0, 1.5, 'egg,milk,gluten'),
('Sorbetto', 'Dessert', 5.0, 1.0, ''),
('Risotto', 'Main', 14.0, NULL, 'milk');
Insert into orders (table_number, created_at) VALUES
(1, '2026-11-20 12:30'),
(2, '2026-11-20 13:05'),
(3, '2026-11-20 20:10'),
(1, '2026-11-21 12:45'),
(4, '2026-11-21 20:30'),
(2, '2026-11-22 19:55');

INSERT INTO order_items (order_id, dish_id, quantity) VALUES
(1, 1, 2), (1, 5, 1),
(2, 3, 1), (2, 6, 2),
(3, 2, 2), (3, 4, 1), (3, 7, 2),
(4, 1, 1), (4, 3, 2),
(5, 1, 3), (5, 6, 1),
(6, 3, 1), (6, 2, 1), (6, 6, 1);
"""
)

print("Data inserted successfully!")


# Query the database
q("SELECT * FROM dishes")
q("SELECT * FROM orders")
q("SELECT COUNT(*) AS order_items FROM order_items")

q("select name , category ,price  from dishes where price < 10 and category <> 'Dessert'")

# find the most expensive dish in each category
q("""
SELECT d.name, d.category, d.price, o.table_number, o.created_at
FROM dishes d
JOIN order_items oi ON d.id = oi.dish_id
JOIN orders o ON oi.order_id = o.id
""")

# using the WHERE clause to filter out dishes with certain allergens
q("""select name ,allergens 
    from dishes 
    where allergens not like '%gluten%' and 
    allergens not like '%milk%' and allergens not like '%egg%'""")

q("""select name from dishes where cost is null""")


# Update the cost of a dish
con.execute("UPDATE dishes SET cost = 9.0 WHERE name = 'Margherita'")
q("SELECT name, cost FROM dishes WHERE name = 'Margherita'")


# Delete a dish from the menu
##con.execute("DELETE FROM dishes WHERE name = 'Sorbetto'")
q("SELECT * FROM dishes WHERE name = 'Sorbetto'")

# readd the deleted dish to the menu
con.executescript
("""
INSERT INTO dishes (name, category, price, cost, allergens) VALUES
('Sorbetto', 'Dessert', 5.0, 1.0, '')""")


q("SELECT * FROM dishes WHERE name = 'Sorbetto'")



# Aggregate functions and GROUP BY
q("""
SELECT
    category,
    COUNT(*) AS n_dishes,
    ROUND(AVG(price), 2) AS avg_price,
    MIN(price) AS cheapest,
    MAX(price) AS most_expensive    
FROM dishes
GROUP BY category
ORDER BY avg_price DESC
""")

# having : filter after grouping

q("""select category, count(*) as n_dishes, avg(price) as avg_price
from dishes  
group by category
having count(*) >=8
""")

q("""
SELECT
    category,                      -- Show category
    COUNT(*) AS n_dishes,          -- Count dishes in category
    ROUND(AVG(price), 2) AS avg_price -- Calculate average price
FROM dishes                        -- Source table
WHERE price > 5                    -- Filter individual dishes first
GROUP BY category                  -- Group remaining dishes by category
HAVING COUNT(*) >= 2               -- Keep groups with at least 2 dishes
ORDER BY avg_price DESC            -- Sort by average price (highest first)
LIMIT 3;                           -- Display only the first 3 groups
""")


# join : combine tables 
## Inner join or join : only rows that match in both tables

q("""select o.id as order_id, o.table_number, o.created_at, 
    d.name as dish_name, d.category, d.price, oi.quantity
    from orders o
    join order_items oi on o.id = oi.order_id   
    join dishes d on oi.dish_id = d.id
    where o.id In (1, 2, 3)
    order by o.id"""
    )


# left join : all rows from the left table and matching rows from the right table,
# if no match, NULLs are returned for right table columns
q("""SELECT d.name, COUNT(oi.id) AS times_ordered
FROM dishes d
LEFT JOIN order_items oi ON oi.dish_id = d.id
GROUP BY d.id
ORDER BY times_ordered"""
    )

# indurty question Revenue per dish (top sellers):
q("""select d.name, sum(oi.quantity) as units , sum(oi.quantity * d.price) as revenue
    from order_items oi
    join dishes d on oi.dish_id = d.id
    group by d.id
    order by revenue desc
    """)

# revenue per day 
q("""select date(o.created_at) as order_date, sum(oi.quantity * d.price) as daily_revenue
    from orders o
    join order_items oi on o.id = oi.order_id
    join dishes d on oi.dish_id = d.id
    group by date(o.created_at)
    order by order_date
    """)


# CASE  if/else inside SQL
q(""" SELECT name, price,
            CASE WHEN price >= 12 THEN 'premium'
                WHEN price >= 8  THEN 'standard'
                ELSE 'budget' END AS price_band
FROM dishes
ORDER BY price DESC
""")

# null handling : coalesce : return first non-null value
q("""select  name, price, cost,
        ROUND(price - cost, 2)  AS margin,
        ROUND(price - COALESCE(cost, 0), 2) AS margin_if_cost_0
FROM dishes WHERE category IN ('Main', 'Pasta')""")    


## subqueries and CTEs with WITH clause
# A CTE gives a name to a temporary result, so long queries read top to bottom.
# Analysts and engineersuse them all the time.

q("""
WITH dish_revenue AS (
SELECT d.id, d.name, d.category,
SUM(oi.quantity * d.price) AS revenue
FROM dishes d
JOIN order_items oi ON oi.dish_id = d.id
GROUP BY d.id
),
category_avg AS (
SELECT category, AVG(revenue) AS avg_rev
FROM dish_revenue GROUP BY category
)
SELECT r.name, r.category, r.revenue, ROUND(c.avg_rev, 2) AS category_avg
FROM dish_revenue r
JOIN category_avg c USING (category)
WHERE r.revenue > c.avg_rev
""")

# Subquery version of a simple question (“dishes more expensive than averageˮ):
q("""select name, category, price
from dishes
where price > (select avg(price) from dishes)""")




### important 

##Window functions
##A window function computes over related rows without collapsing them (unlike GROUP BY)Very common in interviews

q("""
SELECT name, category, price,
RANK()     
OVER (PARTITION BY category ORDER BY price DESC) AS rank_in_cat,
ROUND(AVG(price) OVER (PARTITION BY category), 2)           
AS cat_avg,
ROUND(price - AVG(price) OVER (PARTITION BY category), 2)   AS diff_from_avg
FROM dishes
ORDER BY category, rank_in_cat
""")


## Running total of revenue by day:


q("""
WITH daily AS (
SELECT DATE(o.created_at) AS day, SUM(oi.quantity * d.price) AS revenue
FROM orders o
JOIN order_items oi ON oi.order_id = o.id
JOIN dishes d ON d.id = oi.dish_id
GROUP BY day
)
SELECT day, revenue,
SUM(revenue) OVER (ORDER BY day) AS running_total,
LAG(revenue) OVER (ORDER BY day) AS previous_day
FROM daily
""")


#### 2.14 Indexes and query plans
##An index is like the index of a book: the database finds rows without reading the whole table. Add
##indexes on columns you filter or join on often (foreign keys, dates)

q("EXPLAIN QUERY PLAN SELECT * FROM order_items WHERE dish_id = 3")
con.execute("CREATE INDEX idx_items_dish ON order_items(dish_id)")
q("EXPLAIN QUERY PLAN SELECT * FROM order_items WHERE dish_id = 3")


##  Transactions
# A transaction groups changes so they all succeed or all fail. Example: creating an order and its items
# must happen together


try:
    with con:                                    # starts a transaction, commits at the end
        cur = con.execute("INSERT INTO orders (table_number, created_at) VALUES (5, '2026-11-23 13:00')")
        new_id = cur.lastrowid
        con.execute("INSERT INTO order_items (order_id, dish_id, quantity) VALUES (?, ?, ?)", (new_id, 1, 1))
        con.execute("INSERT INTO order_items (order_id, dish_id, quantity) VALUES (?, ?, ?)", (new_id, 99, 1))  # dish 99 doesn't exist
except sqlite3.IntegrityError as e:
    print("Rolled back:", e)
q("SELECT COUNT(*) AS orders FROM orders") # still 6: the whole order was undone
### This is the A in ACID Atomicity, Consistency, Isolation, Durability),
# the guarantee SQL databases give and many NoSQL setups give only partly.


##  Views

## A view is a saved query you can select from like a table.
# Good for dashboards and for giving an LLM a simple table to read.
con.execute("""
CREATE VIEW dish_sales AS
SELECT d.name, d.category, COALESCE(SUM(oi.quantity), 0) AS units
FROM dishes d LEFT JOIN order_items oi ON oi.dish_id = d.id
GROUP BY d.id
""")
q("SELECT * FROM dish_sales WHERE units = 0")

