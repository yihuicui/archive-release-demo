import unittest
from datetime import date

from ledger import Record, delete_overdue


class OverdueTests(unittest.TestCase):
    today = date(2030, 6, 2)

    def setUp(self):
        self.records = {
            "TMP-DEMO-001": Record("TMP", date(2030, 6, 1)),
            "REG-DEMO-001": Record("REG", date(2030, 6, 1)),
            "TMP-DEMO-002": Record("TMP", self.today),
            "REG-DEMO-002": Record("REG", date(2030, 6, 3)),
        }

    def test_expired_tmp_can_be_deleted(self):
        delete_overdue(self.records, "TMP-DEMO-001", self.today)
        self.assertNotIn("TMP-DEMO-001", self.records)
        self.assertIn("REG-DEMO-001", self.records)

    def test_expired_reg_can_be_deleted(self):
        delete_overdue(self.records, "REG-DEMO-001", self.today)
        self.assertNotIn("REG-DEMO-001", self.records)
        self.assertIn("TMP-DEMO-001", self.records)

    def test_unexpired_records_are_kept(self):
        before = self.records.copy()
        for number in ("TMP-DEMO-002", "REG-DEMO-002"):
            with self.subTest(number=number), self.assertRaisesRegex(ValueError, "未到期"):
                delete_overdue(self.records, number, self.today)
        self.assertEqual(self.records, before)
