import sqlite3
import random
from datetime import datetime, timedelta
from pathlib import Path

DB_PATH = Path(__file__).resolve().parent.parent / "data" / "retail.db"
DB_PATH.parent.mkdir(parents=True, exist_ok=True)

def create_database():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    # Drop existing tables
    tables = ["order_items", "orders", "reviews", "products", "categories", "customers"]
    for t in tables:
        cursor.execute(f"DROP TABLE IF EXISTS {t}")

    # 1. Customers
    cursor.execute("""
    CREATE TABLE customers (
        customer_id INTEGER PRIMARY KEY,
        full_name TEXT NOT NULL,
        email TEXT UNIQUE NOT NULL,
        country TEXT NOT NULL,
        signup_date DATE NOT NULL,
        tier TEXT CHECK(tier IN ('Standard', 'Silver', 'Gold', 'Platinum'))
    )""")

    # 2. Categories
    cursor.execute("""
    CREATE TABLE categories (
        category_id INTEGER PRIMARY KEY,
        category_name TEXT NOT NULL,
        department TEXT NOT NULL
    )""")

    # 3. Products
    cursor.execute("""
    CREATE TABLE products (
        product_id INTEGER PRIMARY KEY,
        product_name TEXT NOT NULL,
        category_id INTEGER,
        unit_price REAL NOT NULL,
        cost_price REAL NOT NULL,
        stock_quantity INTEGER NOT NULL,
        FOREIGN KEY (category_id) REFERENCES categories(category_id)
    )""")

    # 4. Orders
    cursor.execute("""
    CREATE TABLE orders (
        order_id INTEGER PRIMARY KEY,
        customer_id INTEGER,
        order_date DATE NOT NULL,
        status TEXT CHECK(status IN ('Completed', 'Pending', 'Cancelled', 'Returned')),
        shipping_cost REAL NOT NULL,
        FOREIGN KEY (customer_id) REFERENCES customers(customer_id)
    )""")

    # 5. Order Items
    cursor.execute("""
    CREATE TABLE order_items (
        item_id INTEGER PRIMARY KEY,
        order_id INTEGER,
        product_id INTEGER,
        quantity INTEGER NOT NULL,
        unit_sale_price REAL NOT NULL,
        discount_pct REAL DEFAULT 0.0,
        FOREIGN KEY (order_id) REFERENCES orders(order_id),
        FOREIGN KEY (product_id) REFERENCES products(product_id)
    )""")

    # 6. Reviews
    cursor.execute("""
    CREATE TABLE reviews (
        review_id INTEGER PRIMARY KEY,
        product_id INTEGER,
        customer_id INTEGER,
        rating INTEGER CHECK(rating BETWEEN 1 AND 5),
        review_date DATE NOT NULL,
        FOREIGN KEY (product_id) REFERENCES products(product_id),
        FOREIGN KEY (customer_id) REFERENCES customers(customer_id)
    )""")

    # --- Seed Data ---
    countries = ["USA", "UK", "Canada", "Germany", "Australia"]
    tiers = ["Standard", "Silver", "Gold", "Platinum"]
    customers = [
        (i, f"Customer {i}", f"user{i}@example.com", random.choice(countries),
         (datetime(2024, 1, 1) + timedelta(days=random.randint(0, 600))).strftime("%Y-%m-%d"),
         random.choice(tiers))
        for i in range(1, 51)
    ]
    cursor.executemany("INSERT INTO customers VALUES (?, ?, ?, ?, ?, ?)", customers)

    categories = [
        (1, "Laptops", "Electronics"),
        (2, "Smartphones", "Electronics"),
        (3, "Headphones", "Audio"),
        (4, "Office Chairs", "Furniture"),
        (5, "Standing Desks", "Furniture"),
        (6, "Coffee Makers", "Appliances")
    ]
    cursor.executemany("INSERT INTO categories VALUES (?, ?, ?)", categories)

    products = [
        (1, "ProBook 15", 1, 1200.00, 850.00, 45),
        (2, "AirLite 13", 1, 950.00, 680.00, 60),
        (3, "Galaxy Nova", 2, 800.00, 520.00, 120),
        (4, "Pixel Pulse", 2, 700.00, 460.00, 85),
        (5, "QuietMax ANC", 3, 250.00, 110.00, 200),
        (6, "Buds Air", 3, 130.00, 55.00, 300),
        (7, "ErgoMesh Pro", 4, 450.00, 220.00, 30),
        (8, "Executive Leather", 4, 600.00, 310.00, 15),
        (9, "LiftDesk Dual", 5, 550.00, 300.00, 25),
        (10, "BrewMaster Espresso", 6, 320.00, 160.00, 50)
    ]
    cursor.executemany("INSERT INTO products VALUES (?, ?, ?, ?, ?, ?)", products)

    statuses = ["Completed", "Completed", "Completed", "Pending", "Cancelled", "Returned"]
    orders = []
    order_items = []
    item_id = 1

    random.seed(42)  # Deterministic seed for reproducible evaluation
    for oid in range(1, 201):
        cid = random.randint(1, 50)
        odate = (datetime(2025, 1, 1) + timedelta(days=random.randint(0, 360))).strftime("%Y-%m-%d")
        status = random.choice(statuses)
        ship = random.choice([0.0, 9.99, 19.99])
        orders.append((oid, cid, odate, status, ship))

        for _ in range(random.randint(1, 3)):
            pid = random.randint(1, 10)
            qty = random.randint(1, 4)
            base_price = [p[3] for p in products if p[0] == pid][0]
            disc = random.choice([0.0, 0.05, 0.10, 0.15])
            order_items.append((item_id, oid, pid, qty, base_price, disc))
            item_id += 1

    cursor.executemany("INSERT INTO orders VALUES (?, ?, ?, ?, ?)", orders)
    cursor.executemany("INSERT INTO order_items VALUES (?, ?, ?, ?, ?, ?)", order_items)

    reviews = [
        (rid, random.randint(1, 10), random.randint(1, 50), random.randint(1, 5),
         (datetime(2025, 2, 1) + timedelta(days=random.randint(0, 330))).strftime("%Y-%m-%d"))
        for rid in range(1, 121)
    ]
    cursor.executemany("INSERT INTO reviews VALUES (?, ?, ?, ?, ?)", reviews)

    conn.commit()
    conn.close()
    print(f"Database created successfully at {DB_PATH}")

if __name__ == "__main__":
    create_database()