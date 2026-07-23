import unittest
from pathlib import Path

from ui.app import ReceiptApp


class ReceiptAppTests(unittest.TestCase):
    def test_generate_receipt_creates_file(self):
        app = ReceiptApp()
        try:
            app.name_entry.insert(0, "Alice")
            app.amount_entry.insert(0, "20")
            app.bottle_entry.insert(0, "2")

            app.generate_receipt()

            receipt_id = app.receipt_id_label.cget("text")
            self.assertTrue(receipt_id.startswith("RCPT"))

            self.assertTrue((Path("receipts") / f"{receipt_id}.png").exists())
        finally:
            app.window.destroy()


if __name__ == "__main__":
    unittest.main()
