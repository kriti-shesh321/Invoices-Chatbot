import re
import os
import json
from datetime import datetime, timedelta
from dateutil import parser as dateparser 

TXT_DIR = "output/text_output2"
OUT_PATH = "output/invoices2.json"

# Regex shortcuts
DATE_RE = re.compile(r"\b\d{1,2}[./-]\d{1,2}[./-]\d{2,4}\b")
TOKEN_RE = re.compile(r"[A-Za-z0-9][A-Za-z0-9\-\./]{1,40}")
TOTAL_RE = re.compile(r"(?i)(total( due)?|amount due|gross amount|balance due).*?([\d.,]+)")

def try_parse_date(s):
    try:
        dt = dateparser.parse(s, dayfirst=True, fuzzy=True)
        return dt.date().isoformat()
    except Exception:
        return None

def normalize_money(s):
    if not s:
        return None
    s = s.strip()
    if re.match(r"^\d+,\d{2}$", s):
        s = s.replace(",", ".")
    s = s.replace(",", "").replace("$", "").replace("€", "").replace("EUR", "").replace("INR", "")
    s = re.sub(r"[^\d\.]", "", s)
    try:
        return float(s)
    except:
        return None

def has_digit(s): 
    return any(c.isdigit() for c in s)

def looks_like_date(s):
    return bool(re.search(r"\d[./-]\d", s))

def is_unlikely_token(t):
    t_clean = re.sub(r"[^\dA-Za-z]", "", t)
    if len(t_clean) >= 13:
        return True
    if sum(c.isdigit() for c in t_clean) >= 9:
        return True
    if re.fullmatch(r"\d{2,4}", t_clean):
        return True
    return False

def find_good_token(s):
    for token in TOKEN_RE.findall(s):
        tok = token.strip(" :#")
        if has_digit(tok) and not looks_like_date(tok) and not is_unlikely_token(tok):
            low = tok.lower()
            if low not in {"invoice","no","number","date","issued","due","total","subtotal"}:
                return tok
    return None

def extract_invoice_number(text, debug=True):
    # slice immediately after 'Invoice No' label
    m_label = re.search(r"(?i)invoice\s*(?:no\.?|number|#)", text)
    if m_label:
        slice_text = text[m_label.end(): m_label.end()+200]
        tok = find_good_token(slice_text)
        if tok:
            if debug: print("label-slice matched:", tok)
            return tok

    # looking for 'invoice' lines then same/next line
    lines = [ln.strip() for ln in text.splitlines() if ln.strip()]
    for i, ln in enumerate(lines):
        if re.search(r"\binvoice\b", ln, re.IGNORECASE):
            
            after = re.sub(r"(?i).*?\binvoice\b", "", ln)
            tok = find_good_token(after) or find_good_token(ln)
            if tok:
                if debug: print("line-match:", ln, "=>", tok)
                return tok
            
            if i + 1 < len(lines):
                tok = find_good_token(lines[i+1])
                if tok:
                    if debug: print("next-line-match:", lines[i+1], "=>", tok)
                    return tok

    # fallback- reversed token scan with stricter filters
    candidates = [tok for tok in TOKEN_RE.findall(text) if has_digit(tok)]
    for t in reversed(candidates):
        if not looks_like_date(t) and not is_unlikely_token(t) and t.lower() not in {"invoice","no","number","date","issued"}:
            if debug: print("fallback-token:", t)
            return t.strip(" :#")

    if debug: print("invoice_number: none found")
    return None

def extract_vendor(text):
    lines = [ln.strip() for ln in text.splitlines() if ln.strip()]
    if not lines:
        return None
    for i, ln in enumerate(lines):
        if ln.lower().startswith("from:") and i + 1 < len(lines):
            return lines[i+1]
        if re.search(r"bill to|invoice to|ship to", ln, re.IGNORECASE) and i > 0:
            return lines[i-1]
        
    for ln in lines[:5]:
        if not re.search(r"\binvoice\b|\bdate\b", ln, re.IGNORECASE):
            return ln
    return lines[0]

def extract_dates(text):
    invoice_date, due_date = None, None
    # invoice date
    m = re.search(r"(invoice date|date)[:\s]*([^\n\r]{1,30})", text, re.IGNORECASE)
    if m:
        d = re.search(DATE_RE, m.group(2))
        if d: invoice_date = try_parse_date(d.group(0))
    if not invoice_date:
        d = DATE_RE.search(text)
        if d: invoice_date = try_parse_date(d.group(0))
    # due date
    m2 = re.search(r"(due date)[:\s]*([^\n\r]{1,30})", text, re.IGNORECASE)
    if m2:
        d = DATE_RE.search(m2.group(2))
        if d: due_date = try_parse_date(d.group(0))
    # handling the "Due 30 days" type dates
    m3 = re.search(r"due\s+(\d+)\s+days", text, re.IGNORECASE)
    if m3 and invoice_date:
        days = int(m3.group(1))
        due_date = (datetime.fromisoformat(invoice_date) + timedelta(days=days)).date().isoformat()
    return invoice_date, due_date

def extract_total(text):
    for m in TOTAL_RE.finditer(text):
        num = m.group(3)
        if num:
            return num
    all_nums = re.findall(r"[\d,.]+\.\d{2}", text)
    return all_nums[-1] if all_nums else None

def parse_invoice_text(text):
    vendor = extract_vendor(text)
    invoice_number = extract_invoice_number(text)
    invoice_date, due_date = extract_dates(text)
    total_raw = extract_total(text)
    total = normalize_money(total_raw)
    return {
        "vendor": vendor,
        "invoice_number": invoice_number,
        "invoice_date": invoice_date,
        "due_date": due_date,
        "total": total,
        "total_raw": total_raw
    }


invoices = []
if os.path.exists(TXT_DIR):
    for fname in os.listdir(TXT_DIR):
        if not fname.lower().endswith(".txt"):
            continue
        path = os.path.join(TXT_DIR, fname)
        with open(path, "r", encoding="utf-8", errors="ignore") as f:
            text = f.read()
        parsed = parse_invoice_text(text)
        parsed["source_file"] = fname
        invoices.append(parsed)


os.makedirs(os.path.dirname(OUT_PATH), exist_ok=True)
with open(OUT_PATH, "w", encoding="utf-8") as wf:
    json.dump(invoices, wf, indent=2)

print(f"Parsed {len(invoices)} invoices → saved to {OUT_PATH}")

for inv in invoices:
    print(inv["source_file"], "->", inv["vendor"], inv["invoice_number"], inv["total"])