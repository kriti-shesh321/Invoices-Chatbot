# chatbot.py
import re
from datetime import datetime, date
from scripts.queries import (
    invoices_due_in, total_for_vendor, vendors_over,
    invoice_by_number, invoices_between, most_recent_invoice_date
)

# small helper to format money
def fmt_money(x):
    try:
        return "${:,.2f}".format(float(x))
    except:
        return str(x)

def intent_and_entities(q):
    ql = q.lower()
    # due in X days
    m = re.search(r"next\s+(\d+)\s+days|due\s+in\s+(\d+)\s+days", ql)
    if m:
        days = int(m.group(1) or m.group(2))
        return ("due_in", {"days": days})
    # total for vendor
    m = re.search(r"total (?:value )?(?:of )?(?:the )?(?:invoice )?(?:from|for)\s+(.+)", q, flags=re.IGNORECASE)
    if m:
        vendor = m.group(1).strip()
        return ("total_for_vendor", {"vendor": vendor})
    # vendors over amount
    m = re.search(r"vendors .* (?:over|greater than|above)\s*([$€₹]?[\d,\.]+)", ql)
    if m:
        amt = float(m.group(1).replace(",", "").replace("$","").replace("€","").replace("₹",""))
        return ("vendors_over", {"amount": amt})
    # invoice by number
    m = re.search(r"invoice\s+(?:number\s+)?([A-Za-z0-9\-\./]+)", q, flags=re.IGNORECASE)
    if m:
        return ("invoice_lookup", {"number": m.group(1).strip()})
    # date range: between X and Y
    m = re.search(r"between\s+([\d\-/\.]+)\s+and\s+([\d\-/\.]+)", ql)
    if m:
        return ("between", {"start": m.group(1), "end": m.group(2)})
    # fallback
    return (None, {})

def handle_query(q):
    intent, ent = intent_and_entities(q)

    if intent == "due_in":
        days = ent["days"]
        as_of = most_recent_invoice_date()
        res = invoices_due_in(days, as_of=as_of)
        if not res:
            return f"No invoices due in the next {days} days (relative to {as_of})."
        parts = []
        for r in res:
            parts.append(f"{r['vendor']} (due {r['due_date']}, {fmt_money(r['total_num'])})")
        return f"{len(res)} invoice(s): " + ", ".join(parts)

    if intent == "total_for_vendor":
        vendor = ent["vendor"]
        total, rows = total_for_vendor(vendor)
        if not rows:
            return f"No invoices found for vendor matching '{vendor}'."
        return f"Total value of invoice(s) from {vendor}: {fmt_money(total)}"

    if intent == "vendors_over":
        amt = ent["amount"]
        rows = vendors_over(amt)
        if not rows:
            return f"No vendors found with invoice total over {fmt_money(amt)}."
        parts = [f"{v} ({fmt_money(t)})" for v, t in rows]
        return "Vendors with invoices over {0}: ".format(fmt_money(amt)) + ", ".join(parts)

    if intent == "invoice_lookup":
        num = ent["number"]
        rows = invoice_by_number(num)
        if not rows:
            return f"No invoice found matching '{num}'."
        parts = [
            f"{r.get('vendor','?')} (#{r.get('invoice_number')}, {r.get('invoice_date')}, {fmt_money(r.get('total') or r.get('total_num') or 0)})"
            for r in rows
        ]
        return "Invoice details: " + ", ".join(parts)

    if intent == "between":
        start = ent["start"]
        end = ent["end"]
        try:
            s = datetime.fromisoformat(start).date() if "-" in start else datetime.fromisoformat(start.replace("/","-")).date()
            e = datetime.fromisoformat(end).date() if "-" in end else datetime.fromisoformat(end.replace("/","-")).date()
        except Exception:
            return "Couldn't parse dates — use YYYY-MM-DD or DD/MM/YYYY formats."
        rows = invoices_between(s, e)
        if not rows:
            return f"No invoices between {s} and {e}."
        parts = [f"{r['vendor']} (#{r['invoice_number']}, {r['invoice_date']}, {fmt_money(r['total_num'])})" for r in rows]
        return f"Invoices between {s} and {e}: " + ", ".join(parts)

    return "Sorry — I didn't understand. Try: 'How many invoices are due in the next 7 days?', 'Total value of invoice from Microsoft', or 'List vendors with invoices over 2000'."

if __name__ == "__main__":
    print("Invoice chatbot — type 'exit' to quit.")
    while True:
        q = input("Q: ").strip()
        if not q or q.lower() in {"exit","quit"}:
            break
        print("A:", handle_query(q))
        print()