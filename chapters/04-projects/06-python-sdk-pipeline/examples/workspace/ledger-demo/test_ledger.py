import unittest
from decimal import Decimal

from ledger import parse_amount


class ParseAmountTest(unittest.TestCase):
    def test_plain(self):
        self.assertEqual(parse_amount("12.50"), Decimal("12.50"))

    def test_thousands_separator(self):
        self.assertEqual(parse_amount("1,234.50"), Decimal("1234.50"))

    def test_sign_and_spacing(self):
        self.assertEqual(parse_amount(" $1,000.00 "), Decimal("1000.00"))


if __name__ == "__main__":
    unittest.main()
