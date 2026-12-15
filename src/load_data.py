"""Read the Superstore CSV with Python's built-in csv module."""

import csv
from datetime import datetime
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
DATA_FILE = ROOT / "data" / "source.csv"


def load_rows(path=DATA_FILE):
    """Return CSV rows as dictionaries with numeric and date values parsed."""
    rows = []
    with path.open("r", encoding="utf-8-sig", newline="") as csv_file:
        reader = csv.DictReader(csv_file)
        required = {"Order Date", "Region", "Category", "Sales", "Quantity", "Profit"}
        missing = required.difference(reader.fieldnames or [])
        if missing:
            raise ValueError("В CSV нет обязательных столбцов: " + ", ".join(sorted(missing)))
        for raw in reader:
            rows.append({
                **raw,
                "Order Date": datetime.strptime(raw["Order Date"], "%m/%d/%Y").date(),
                "Sales": float(raw["Sales"]),
                "Quantity": int(float(raw["Quantity"])),
                "Profit": float(raw["Profit"]),
            })
    return rows
