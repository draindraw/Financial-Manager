# tests/test_reports.py
import unittest
import tempfile
import os

import db as _db_module

class ReportsTests(unittest.TestCase):
    def setUp(self):
        # set up temporary DB
        self.tmpfile = tempfile.NamedTemporaryFile(delete=False)
        _db_module.DB_PATH = self.tmpfile.name
        _db_module.init_db()

        import auth
        import transactions
        import reports

        self.auth = auth
        self.transactions = transactions
        self.reports = reports

        # create user
        ok = self.auth.register("report_user", "pwd")
        assert ok
        self.user_id = self.auth.authenticate("report_user", "pwd")
        self.assertIsNotNone(self.user_id)

        # populate data spanning months and categories
        # Jan 2025
        self.transactions.add_transaction(self.user_id, "income", 3000.0, "Salary", "", "2025-01-03")
        self.transactions.add_transaction(self.user_id, "expense", 400.0, "Rent", "", "2025-01-05")
        self.transactions.add_transaction(self.user_id, "expense", 150.0, "Groceries", "", "2025-01-10")
        # Feb 2025
        self.transactions.add_transaction(self.user_id, "income", 3200.0, "Salary", "", "2025-02-03")
        self.transactions.add_transaction(self.user_id, "expense", 420.0, "Rent", "", "2025-02-05")
        self.transactions.add_transaction(self.user_id, "expense", 200.0, "Groceries", "", "2025-02-12")
        # Dec 2024
        self.transactions.add_transaction(self.user_id, "income", 2800.0, "Salary", "", "2024-12-25")
        self.transactions.add_transaction(self.user_id, "expense", 300.0, "Gifts", "", "2024-12-26")

    def tearDown(self):
        try:
            os.unlink(_db_module.DB_PATH)
        except Exception:
            pass

    def test_monthly_report_january(self):
        rpt = self.reports.monthly_report(self.user_id, 2025, 1)
        self.assertAlmostEqual(rpt["income"], 3000.0)
        self.assertAlmostEqual(rpt["expense"], 550.0)  # 400 + 150
        self.assertAlmostEqual(rpt["savings"], 3000.0 - 550.0)
        # by category
        self.assertIn("Rent", rpt["by_category"])
        self.assertIn("Groceries", rpt["by_category"])
        self.assertAlmostEqual(rpt["by_category"]["Rent"], 400.0)
        self.assertAlmostEqual(rpt["by_category"]["Groceries"], 150.0)

    def test_monthly_report_february(self):
        rpt = self.reports.monthly_report(self.user_id, 2025, 2)
        self.assertAlmostEqual(rpt["income"], 3200.0)
        self.assertAlmostEqual(rpt["expense"], 620.0)  # 420 + 200
        self.assertAlmostEqual(rpt["savings"], 3200.0 - 620.0)

    def test_yearly_report_2025(self):
        yr = self.reports.yearly_report(self.user_id, 2025)
        # income in 2025 = 3000 + 3200 = 6200
        # expenses in 2025 = 550 + 620 = 1170
        self.assertAlmostEqual(yr["income"], 6200.0)
        self.assertAlmostEqual(yr["expense"], 1170.0)
        self.assertAlmostEqual(yr["savings"], 6200.0 - 1170.0)

    def test_yearly_report_2024(self):
        yr = self.reports.yearly_report(self.user_id, 2024)
        self.assertAlmostEqual(yr["income"], 2800.0)
        self.assertAlmostEqual(yr["expense"], 300.0)
        self.assertAlmostEqual(yr["savings"], 2800.0 - 300.0)

if __name__ == "__main__":
    unittest.main()
