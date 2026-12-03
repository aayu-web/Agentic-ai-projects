
import sqlite3
import random
from datetime import datetime, timedelta
from pathlib import Path


DB_PATH = Path(__file__).resolve().parent.parent / "data" / "products.db"


def create_transactions_db():

    DB_PATH.parent.mkdir(parents=True, exist_ok=True)

    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    cursor.execute("""
        DROP TABLE IF EXISTS transactions
    """)

    cursor.execute("""
        CREATE TABLE transactions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            product_id INTEGER,
            product_name TEXT,
            brand TEXT,
            category TEXT,
            color TEXT,
            action TEXT,
            qty_delta INTEGER,
            unit_price REAL,
            notes TEXT,
            ts DATETIME
        )
    """)

    products = [
        (1, "Running Shoes", "Nike", "Footwear", "Black", 120),
        (2, "Running Shoes", "Nike", "Footwear", "White", 100),
        (3, "T-Shirt", "Adidas", "Clothing", "Blue", 150),
        (4, "T-Shirt", "Adidas", "Clothing", "Black", 130),
        (5, "Smart Watch", "Samsung", "Electronics", "Black", 80),
        (6, "Smart Watch", "Samsung", "Electronics", "Silver", 70),
        (7, "Backpack", "Puma", "Accessories", "Blue", 90),
        (8, "Backpack", "Puma", "Accessories", "Red", 85),
    ]

    actions = ["sale", "restock", "price_update"]

    for product in products:

        product_id, name, brand, category, color, initial_stock = product

        current_time = datetime.now() - timedelta(days=30)

        cursor.execute("""
            INSERT INTO transactions
            (product_id, product_name, brand, category, color,
             action, qty_delta, unit_price, notes, ts)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            product_id, name, brand, category, color,
            "insert", initial_stock, 100.0,
            "Initial inventory", current_time
        ))

        for _ in range(35):

            action = random.choice(actions)

            if action == "sale":
                quantity = random.randint(1, 10)
                qty_delta = -quantity
                unit_price = round(random.uniform(30, 300), 2)
                notes = "Product sold"

            elif action == "restock":
                qty_delta = random.randint(10, 30)
                unit_price = None
                notes = "Inventory restocked"

            else:
                qty_delta = 0
                unit_price = round(random.uniform(30, 300), 2)
                notes = "Price updated"

            current_time += timedelta(
                hours=random.randint(1, 24)
            )

            cursor.execute("""
                INSERT INTO transactions
                (product_id, product_name, brand, category, color,
                 action, qty_delta, unit_price, notes, ts)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                product_id, name, brand, category, color,
                action, qty_delta, unit_price, notes, current_time
            ))

    conn.commit()
    conn.close()

    print(f"Database created successfully: {DB_PATH}")


if __name__ == "__main__":
    create_transactions_db()
