# tests/test_transactions.py
import unittest
import tempfile
import os
import sqlite3

import db as _db_module  # imported to override DB_PATH before using other modules

class TransactionsTests(unittest.TestCase):
    def setUp(self):
        # create a temporary sqlite file and point the project to it
        self.tmpfile = tempfile.NamedTemporaryFile(delete=False)
        _db_module.DB_PATH = self.tmpfile.name
        # initialize schema
        _db_module.init_db()

        # now import other modules (they will use db.get_conn which reads DB_PATH)
        import auth
        import transactions

        self.auth = auth
        self.transactions = transactions

        # register a test user and authenticate to get id
        ok = self.auth.register("tx_tester", "password")
        assert ok, "failed to create test user"
        self.user_id = self.auth.authenticate("tx_tester", "password")
        self.assertIsNotNone(self.user_id)

    def tearDown(self):
        try:
            os.unlink(_db_module.DB_PATH)
        except Exception:
            pass

    def test_add_and_list_transactions(self):
        # add two transactions
        tx1 = self.transactions.add_transaction(self.user_id, "income", 1000.0, "Salary", "Monthly salary", "2025-01-05")
        tx2 = self.transactions.add_transaction(self.user_id, "expense", 150.0, "Groceries", "Walmart", "2025-01-07")
        self.assertIsInstance(tx1, int)
        self.assertIsInstance(tx2, int)

        rows = self.transactions.list_transactions(self.user_id)
        # ensure both present
        self.assertEqual(len(rows), 2)
        amounts = sorted([r["amount"] for r in rows])
        self.assertEqual(amounts, [150.0, 1000.0])

    def test_update_transaction(self):
        tx = self.transactions.add_transaction(self.user_id, "expense", 50.0, "Snacks", "chips", "2025-02-01")
        # update amount and category
        ok = self.transactions.update_transaction(tx, self.user_id, amount=75.5, category="Food")
        self.assertTrue(ok)
        rows = self.transactions.list_transactions(self.user_id)
        self.assertEqual(len(rows), 1)
        r = rows[0]
        self.assertAlmostEqual(r["amount"], 75.5)
        self.assertEqual(r["category"], "Food")

    def test_delete_transaction(self):
        tx = self.transactions.add_transaction(self.user_id, "income", 200.0, "Gift", "", "2025-03-01")
        rows_before = self.transactions.list_transactions(self.user_id)
        self.assertTrue(any(r["id"] == tx for r in rows_before))
        ok = self.transactions.delete_transaction(tx, self.user_id)
        self.assertTrue(ok)
        rows_after = self.transactions.list_transactions(self.user_id)
        self.assertFalse(any(r["id"] == tx for r in rows_after))

    def test_date_filters(self):
        # add three transactions across dates
        self.transactions.add_transaction(self.user_id, "income", 100.0, "A", "", "2024-12-31")
        self.transactions.add_transaction(self.user_id, "income", 200.0, "B", "", "2025-01-15")
        self.transactions.add_transaction(self.user_id, "income", 300.0, "C", "", "2025-02-01")

        # filter for January 2025 only
        rows = self.transactions.list_transactions(self.user_id, start_date="2025-01-01", end_date="2025-01-31")
        self.assertEqual(len(rows), 1)
        self.assertAlmostEqual(rows[0]["amount"], 200.0)

if __name__ == "__main__":
    unittest.main()
