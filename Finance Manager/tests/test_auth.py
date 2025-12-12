# tests/test_auth.py
import unittest
import tempfile
from db import init_db, DB_PATH, get_conn
import os
from auth import register, authenticate

class AuthTests(unittest.TestCase):
    def setUp(self):
        # use a temporary DB path for tests
        self.orig = DB_PATH
        tmp = tempfile.NamedTemporaryFile(delete=False)
        os.environ["PFM_TEST_DB"] = tmp.name
        # override DB_PATH in db module
        import importlib, db
        db.DB_PATH = tmp.name
        init_db()

    def tearDown(self):
        import db
        try:
            os.unlink(db.DB_PATH)
        except Exception:
            pass

    def test_register_and_auth(self):
        ok = register("tester", "pass")
        self.assertTrue(ok)
        uid = authenticate("tester", "pass")
        self.assertIsNotNone(uid)
        self.assertIsNone(authenticate("tester", "wrong"))

if __name__ == "__main__":
    unittest.main()
