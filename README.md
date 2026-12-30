# Boy in Tech — Checkout reliability demo

A small local educational Python/SQLite example. It simulates the service layer of an order checkout for one stock item. No HTTP server, credentials, actual customers or payments. Requires Python 3.8+ with the standard library.

```sh
python3 demo.py
python3 -m unittest -v
python3 query_plan.py
```

To observe the expected failing regression test against the deliberately broken version on macOS/Linux:

```sh
CHECKOUT_MODE=broken python3 -m unittest test_checkout.TestCheckout.test_retry
```

Then run the full test suite as above (without the environment variable).

The repaired implementation checks repeated customer/request keys, rejects changed quantities, updates inventory and creates the order within a transaction, and enforces a unique key combination in SQLite. It is intentionally simple and not a production payment design. The query-plan script uses separately generated data and compares the same result before and after creating an index; timing will vary by system.
