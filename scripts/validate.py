import json
import csv
import os
from datetime import datetime

IN_PATH = "output/invoices.json"
OUT_PATH = "output/to_fix.csv"

def looks_like_date(s):
    try:
        datetime.fromisoformat(s)
        return True
    except Exception:
        return False

issues = []

with open(IN_PATH, "r", encoding="utf-8") as f:
    invoices = json.load(f)

for inv in invoices:
    src = inv.get("source_file", "?")

    # invoice_number check
    if not inv.get("invoice_number"):
        issues.append([src, "invoice_number", "", "Missing invoice number"])

    # vendor check
    vendor = inv.get("vendor")
    if vendor:
        if vendor.isdigit():
            issues.append([src, "vendor", vendor, "Vendor is numeric"])
        elif looks_like_date(vendor):
            issues.append([src, "vendor", vendor, "Vendor looks like a date"])

    # total check
    total = inv.get("total")
    if total in (None, 0.0):
        issues.append([src, "total", total, "Missing or zero total"])

# Save issues in invoices.json to CSV
os.makedirs(os.path.dirname(OUT_PATH), exist_ok=True)
with open(OUT_PATH, "w", newline="", encoding="utf-8") as f:
    writer = csv.writer(f)
    writer.writerow(["source_file", "field", "raw_value", "note"])
    writer.writerows(issues)

print(f"Found {len(issues)} issues → saved to {OUT_PATH}")

# also save bad sources as JSON
bad_files = sorted(set(i[0] for i in issues))
with open("output/bad_invoices.json", "w", encoding="utf-8") as f:
    json.dump(bad_files, f, indent=2)

print(f"Also saved {len(bad_files)} bad invoice files → output/bad_invoices.json")
