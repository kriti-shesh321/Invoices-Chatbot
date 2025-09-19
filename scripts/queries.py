# queries.py
import pandas as pd
from datetime import datetime, date, timedelta

INVOICES_PATH = "output/invoices.json"

def _load_df():
    d = pd.read_json(INVOICES_PATH)
    if "invoice_date" in d.columns:
        d["invoice_date_parsed"] = pd.to_datetime(d["invoice_date"], errors="coerce").dt.date
    else:
        d["invoice_date_parsed"] = pd.NaT
    if "due_date" in d.columns:
        d["due_date_parsed"] = pd.to_datetime(d["due_date"], errors="coerce").dt.date
    else:
        d["due_date_parsed"] = pd.NaT
    d["total_num"] = pd.to_numeric(d.get("total", pd.Series()), errors="coerce").fillna(0.0)
    return d

def most_recent_invoice_date():
    d = _load_df()
    valid_dates = d["invoice_date_parsed"].dropna()
    if not valid_dates.empty:
        m = valid_dates.max()
        return m
    return date.today()

def invoices_due_in(days, as_of=None):
    if as_of is None:
        as_of = date.today()
    cutoff = as_of + timedelta(days=days)
    d = _load_df()
    sel = d.dropna(subset=["due_date_parsed"])
    res = sel[(sel["due_date_parsed"] >= as_of) & (sel["due_date_parsed"] <= cutoff)]
    return res[["vendor", "invoice_number", "due_date", "total_num"]].to_dict(orient="records")

def total_for_vendor(vendor_name):
    d = _load_df()
    mask = d["vendor"].fillna("").str.contains(vendor_name, case=False, na=False)
    matched = d.loc[mask]
    return float(matched["total_num"].sum()), matched[["vendor","invoice_number","total_num"]].to_dict(orient="records")

def vendors_over(amount):
    d = _load_df()
    m = d[d["total_num"] > amount]
    return list(zip(m["vendor"].tolist(), m["total_num"].tolist()))

def invoice_by_number(number):
    d = _load_df()
    m = d[d["invoice_number"].fillna("").astype(str).str.contains(str(number), case=False, na=False)]
    return m.to_dict(orient="records")

def invoices_between(start_date, end_date):
    d = _load_df()
    if isinstance(start_date, str):
        start_date = datetime.fromisoformat(start_date).date()
    if isinstance(end_date, str):
        end_date = datetime.fromisoformat(end_date).date()
    sel = d.dropna(subset=["invoice_date_parsed"])
    m = sel[(sel["invoice_date_parsed"] >= start_date) & (sel["invoice_date_parsed"] <= end_date)]
    return m[["vendor","invoice_number","invoice_date","total_num"]].to_dict(orient="records")