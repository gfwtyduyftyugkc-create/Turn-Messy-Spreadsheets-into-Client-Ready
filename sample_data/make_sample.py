"""Generates a deliberately messy sales CSV for testing/demo videos."""
import csv
import random
from datetime import date, timedelta

random.seed(42)

products = [("Wireless Mouse", 24.99, "Electronics"), ("USB-C Hub", 49.50, "Electronics"),
            ("Desk Lamp", 32.00, "Home Office"), ("Notebook Set", 12.75, "Stationery"),
            ("Standing Desk Mat", 58.90, "Home Office"), ("Gel Pens 10pk", 8.99, "Stationery"),
            ("Laptop Stand", 39.99, "Electronics"), ("Monitor Arm", 89.00, "Electronics")]
customers = ["Acme Corp", "brightside llc", "NORTHWIND TRADERS", "Zenith Ltd",
             "Oak & Pine Co", "Delta Retail", "Summit Goods", "Blue Harbor Inc"]
regions = ["USA", "UK", "Germany", "UAE", "Saudi Arabia", "Canada"]
date_fmts = ["%Y-%m-%d", "%m/%d/%Y", "%d %b %Y"]

rows = []
start = date(2025, 7, 1)
for i in range(400):
    d = start + timedelta(days=random.randint(0, 330))
    prod, price, cat = random.choice(products)
    qty = random.randint(1, 12)
    total = qty * price
    total_str = random.choice([f"${total:,.2f}", f"{total:.2f}", f"{total:,.2f} USD"])
    price_str = random.choice([f"${price}", f"{price}"])
    cust = random.choice(customers)
    if random.random() < 0.1:
        cust = "  " + cust + "  "          # stray whitespace
    rows.append([d.strftime(random.choice(date_fmts)), prod, str(qty),
                 price_str, total_str, cust, cat, random.choice(regions)])

# inject mess: duplicates, blank rows, a bad row
rows += random.sample(rows, 12)                      # duplicates
for idx in sorted(random.sample(range(len(rows)), 6), reverse=True):
    rows.insert(idx, ["", "", "", "", "", "", "", ""])   # blank rows
rows.insert(50, ["2025-13-45", "Mystery Item", "two", "??", "N/A", "", "", ""])

with open("messy_sales.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["Exported from LegacyPOS v2.3"])          # junk row above header
    w.writerow([])
    w.writerow(["Order Date", "Product Name", "Qty", "Unit Price", "Total Amount",
                "Customer", "Category", "Country"])
    w.writerows(rows)

print(f"Wrote messy_sales.csv with {len(rows)} data rows")
