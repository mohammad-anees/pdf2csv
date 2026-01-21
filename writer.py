# =====================
# writer.py
# =====================
import csv
from pathlib import Path

class CSVWriter:
    def __init__(self, out_path: str, fieldnames: list):
        self.out_path = Path(out_path)
        self.fieldnames = fieldnames
        self.initialized = self.out_path.exists()

    def write(self, row: dict):
        with self.out_path.open("a", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=self.fieldnames)
            if not self.initialized:
                writer.writeheader()
                self.initialized = True
            writer.writerow(row)