"""Show the same request against the broken version and the fixed version."""
from checkout import connect, initialize, checkout, state

def demo(fixed):
    db = connect()
    initialize(db, fixed=fixed)
    print("FIXED" if fixed else "BEFORE FIX")
    print("Initial inventory: 10")
    for i in range(2):
        order_id = checkout(db, 42, "checkout-001", 1, fixed=fixed)
        orders, stock = state(db)
        print(f"Request {i+1} | key=checkout-001 | order={order_id} | orders={orders} | stock={stock}")
    print("Expected: orders=1 | stock=9")
    print("PASS" if state(db)==(1,9) else "FAIL")
    db.close()

if __name__ == "__main__":
    demo(False)
    print()
    demo(True)
