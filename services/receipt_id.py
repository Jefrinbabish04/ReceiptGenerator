from pathlib import Path

RECEIPT_FILE = Path("receipt_number.txt")


def generate_receipt_id():
    if not RECEIPT_FILE.exists():
        RECEIPT_FILE.write_text("0")

    number = int(RECEIPT_FILE.read_text())

    number += 1

    RECEIPT_FILE.write_text(str(number))

    return f"RCPT{number:04d}"