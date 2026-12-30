import os
import tempfile
import unittest
from pathlib import Path
from threading import Barrier
from concurrent.futures import ThreadPoolExecutor
from checkout import connect, initialize, checkout, state

class TestCheckout(unittest.TestCase):
    def setUp(self):
        # Set CHECKOUT_MODE=broken to demonstrate the expected failing retry test.
        self.fixed = os.getenv("CHECKOUT_MODE") != "broken"
        self.db = connect()
        initialize(self.db, fixed=self.fixed)

    def tearDown(self):
        self.db.close()

    def submit(self, key="checkout-001", quantity=1, customer=42):
        return checkout(self.db, customer, key, quantity, fixed=self.fixed)

    def test_retry(self):
        first = self.submit()
        second = self.submit()
        self.assertEqual(first, second)
        self.assertEqual(state(self.db), (1, 9))

    def test_new_request(self):
        first = self.submit()
        second = self.submit("checkout-002")
        self.assertNotEqual(first, second)
        self.assertEqual(state(self.db), (2, 8))

    def test_changed_payload(self):
        self.submit()
        with self.assertRaises(ValueError):
            self.submit(quantity=2)
        self.assertEqual(state(self.db), (1,9))

    def test_insufficient_stock(self):
        with self.assertRaises(ValueError):
            self.submit(quantity=11)
        self.assertEqual(state(self.db), (0,10))

    def test_invalid_quantity(self):
        for qty in (0, -1, True, 1.5):
            with self.subTest(qty=qty), self.assertRaises(ValueError):
                self.submit(quantity=qty)
        self.assertEqual(state(self.db), (0,10))

    def test_same_key_different_customers(self):
        first = self.submit(customer=42)
        second = self.submit(customer=43)
        self.assertNotEqual(first, second)
        self.assertEqual(state(self.db), (2,8))

    def test_concurrent_retry(self):
        with tempfile.TemporaryDirectory() as folder:
            path = str(Path(folder) / "shop.db")
            db = connect(path)
            initialize(db, fixed=self.fixed)
            db.close()
            barrier = Barrier(2)
            def submit():
                conn = connect(path)
                try:
                    barrier.wait(timeout=5)
                    return checkout(conn,42,"same-request",fixed=self.fixed)
                finally:
                    conn.close()
            with ThreadPoolExecutor(max_workers=2) as executor:
                ids = list(executor.map(lambda _: submit(), range(2)))
            db = connect(path)
            try:
                self.assertEqual(ids[0],ids[1])
                self.assertEqual(state(db),(1,9))
            finally:
                db.close()

if __name__ == "__main__":
    unittest.main()
