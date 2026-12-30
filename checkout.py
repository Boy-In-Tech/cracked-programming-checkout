"""Educational checkout service: one stock item; no real payments or network."""
import sqlite3

def connect(path=":memory:"):
    return sqlite3.connect(path, isolation_level=None, timeout=5)

def initialize(db, fixed=True, stock=10):
    db.executescript("""
    CREATE TABLE inventory (quantity INTEGER NOT NULL CHECK(quantity >= 0));
    CREATE TABLE orders (
        id INTEGER PRIMARY KEY,
        customer_id INTEGER NOT NULL,
        request_key TEXT NOT NULL,
        quantity INTEGER NOT NULL CHECK(quantity > 0)
    );
    """)
    db.execute("INSERT INTO inventory VALUES (?)", (stock,))
    if fixed:
        db.execute("CREATE UNIQUE INDEX unique_request ON orders(customer_id, request_key)")

def checkout(db, customer_id, request_key, quantity=1, fixed=True):
    if type(quantity) is not int or quantity < 1:
        raise ValueError("quantity must be a positive integer")
    if type(customer_id) is not int or customer_id < 1:
        raise ValueError("invalid customer")
    if not isinstance(request_key, str) or not request_key.strip():
        raise ValueError("request key required")
    db.execute("BEGIN IMMEDIATE")
    try:
        if fixed:
            existing = db.execute(
                "SELECT id, quantity FROM orders WHERE customer_id=? AND request_key=?",
                (customer_id, request_key)
            ).fetchone()
            if existing is not None:
                order_id, original_quantity = existing
                if quantity != original_quantity:
                    raise ValueError("request key reused with different quantity")
                db.commit()
                return order_id
        result = db.execute(
            "UPDATE inventory SET quantity=quantity-? WHERE quantity>=?",
            (quantity, quantity)
        )
        if result.rowcount != 1:
            raise ValueError("insufficient stock")
        order_id = db.execute(
            "INSERT INTO orders(customer_id, request_key, quantity) VALUES (?,?,?)",
            (customer_id, request_key, quantity)
        ).lastrowid
        db.commit()
        return order_id
    except Exception:
        db.rollback()
        raise

def state(db):
    count = db.execute("SELECT COUNT(*) FROM orders").fetchone()[0]
    stock = db.execute("SELECT quantity FROM inventory").fetchone()[0]
    return count, stock
