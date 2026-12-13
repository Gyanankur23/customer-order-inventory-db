import sqlite3
from pathlib import Path


SCHEMA = """
PRAGMA foreign_keys = ON;
CREATE TABLE customers (
    customer_id INTEGER PRIMARY KEY,
    customer_name TEXT NOT NULL,
    email TEXT NOT NULL UNIQUE,
    city TEXT NOT NULL
); 
CREATE TABLE products (
    product_id INTEGER PRIMARY KEY,
    product_name TEXT NOT NULL,
    category TEXT NOT NULL,
    stock_quantity INTEGER NOT NULL CHECK (stock_quantity >= 0),
    reorder_level INTEGER NOT NULL CHECK (reorder_level >= 0),
    unit_cost REAL NOT NULL CHECK (unit_cost >= 0)
);
CREATE TABLE orders (
    order_id INTEGER PRIMARY KEY,
    customer_id INTEGER NOT NULL REFERENCES customers(customer_id),
    order_date TEXT NOT NULL,
    status TEXT NOT NULL CHECK (status IN ('pending', 'paid', 'shipped', 'delivered', 'cancelled'))
);
CREATE TABLE order_items (
    order_item_id INTEGER PRIMARY KEY,
    order_id INTEGER NOT NULL REFERENCES orders(order_id),
    product_id INTEGER NOT NULL REFERENCES products(product_id),
    quantity INTEGER NOT NULL CHECK (quantity > 0),
    unit_price REAL NOT NULL CHECK (unit_price >= 0)
);
"""

QUERIES = {
    "repeat_buyers": "SELECT customer_id, COUNT(DISTINCT order_id) AS order_count FROM orders WHERE status != 'cancelled' GROUP BY customer_id HAVING COUNT(DISTINCT order_id) > 1 ORDER BY order_count DESC",
    "low_stock": "SELECT product_id, product_name, stock_quantity, reorder_level FROM products WHERE stock_quantity <= reorder_level ORDER BY stock_quantity",
    "unfulfilled_orders": "SELECT order_id, customer_id, order_date, status FROM orders WHERE status IN ('pending', 'paid') ORDER BY order_date",
    "monthly_revenue": "SELECT strftime('%Y-%m', o.order_date) AS month, SUM(oi.quantity * oi.unit_price) AS revenue FROM orders o JOIN order_items oi ON o.order_id = oi.order_id WHERE o.status != 'cancelled' GROUP BY month ORDER BY month",
    "top_products": "SELECT p.product_name, SUM(oi.quantity) AS units_sold, SUM(oi.quantity * oi.unit_price) AS revenue FROM order_items oi JOIN products p ON oi.product_id = p.product_id GROUP BY p.product_id ORDER BY revenue DESC LIMIT 10",
    "category_revenue": "SELECT p.category, SUM(oi.quantity * oi.unit_price) AS revenue, SUM(oi.quantity) AS units_sold FROM order_items oi JOIN products p ON oi.product_id = p.product_id GROUP BY p.category ORDER BY revenue DESC",
    "customers_without_orders": "SELECT c.customer_id, c.customer_name, c.city FROM customers c LEFT JOIN orders o ON c.customer_id = o.customer_id WHERE o.order_id IS NULL",
    "orders_without_items": "SELECT o.order_id, o.customer_id, o.order_date FROM orders o LEFT JOIN order_items oi ON o.order_id = oi.order_id WHERE oi.order_item_id IS NULL",
    "average_order_value": "SELECT AVG(order_total) AS average_order_value FROM (SELECT o.order_id, SUM(oi.quantity * oi.unit_price) AS order_total FROM orders o JOIN order_items oi ON o.order_id = oi.order_id WHERE o.status != 'cancelled' GROUP BY o.order_id)",
    "inventory_value": "SELECT SUM(stock_quantity * unit_cost) AS inventory_value FROM products",
    "daily_orders": "SELECT order_date, COUNT(*) AS orders, SUM(total) AS revenue FROM (SELECT o.order_id, o.order_date, SUM(oi.quantity * oi.unit_price) AS total FROM orders o JOIN order_items oi ON o.order_id = oi.order_id WHERE o.status != 'cancelled' GROUP BY o.order_id) GROUP BY order_date ORDER BY order_date",
}


def create_database(database_path, seed=True):
    Path(database_path).parent.mkdir(parents=True, exist_ok=True)
    connection = sqlite3.connect(database_path)
    connection.executescript(SCHEMA)
    if seed:
        connection.executemany("INSERT INTO customers VALUES (?, ?, ?, ?)", [(1, "Asha Rao", "asha@example.com", "Pune"), (2, "Vikram Shah", "vikram@example.com", "Mumbai"), (3, "Meera Iyer", "meera@example.com", "Bengaluru")])
        connection.executemany("INSERT INTO products VALUES (?, ?, ?, ?, ?, ?)", [(1, "Keyboard", "Electronics", 8, 10, 300), (2, "Notebook", "Stationery", 25, 15, 80), (3, "Desk Lamp", "Furniture", 4, 5, 500)])
        connection.executemany("INSERT INTO orders VALUES (?, ?, ?, ?)", [(1, 1, "2026-01-05", "delivered"), (2, 1, "2026-02-08", "shipped"), (3, 2, "2026-02-10", "pending")])
        connection.executemany("INSERT INTO order_items VALUES (?, ?, ?, ?, ?)", [(1, 1, 1, 2, 500), (2, 1, 2, 3, 120), (3, 2, 1, 1, 500), (4, 3, 3, 1, 900)])
    connection.commit()
    return connection


def run_query(connection, name):
    return connection.execute(QUERIES[name]).fetchall()
