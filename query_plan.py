"""Demonstrate why a query can become expensive as a database grows."""
import sqlite3
from time import perf_counter
from statistics import median
db = sqlite3.connect(":memory:")
db.execute("CREATE TABLE orders(id INTEGER PRIMARY KEY, customer_id INTEGER, quantity INTEGER)")
db.executemany("INSERT INTO orders(customer_id,quantity) VALUES (?,?)",
               ((i % 1000, 1) for i in range(50_000)))
db.commit()
sql = "SELECT id, quantity FROM orders WHERE customer_id = ?"
def trial():
    rows = db.execute(sql,(42,)).fetchall()
    times = []
    for _ in range(31):
        start=perf_counter()
        db.execute(sql,(42,)).fetchall()
        times.append(perf_counter()-start)
    print(db.execute("EXPLAIN QUERY PLAN "+sql,(42,)).fetchone()[3])
    print(f"Matching rows: {len(rows)} | median query {median(times)*1000:.3f} ms (this run only)")
    return rows
print("Before index")
before=trial()
db.execute("CREATE INDEX idx_customer ON orders(customer_id)")
print("\nAfter index")
after=trial()
assert sorted(before)==sorted(after)
db.close()
