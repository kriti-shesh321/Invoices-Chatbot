# Invoice Chatbot Assignment

## Overview
This project implements a small chatbot that can read invoices (from PDF or image samples), parse them into structured data, and answer basic queries such as:

- **How many invoices are due in the next 7 days?**
- **What is the total value of the invoice from Microsoft?**
- **List all vendors with invoices > $2,000.**

It uses OCR (Tesseract) and PDF text extraction (pdfplumber) to process invoices, regex/heuristics to extract fields, and a simple rule-based chatbot for Q&A.

---

## Project Structure
```
project-root/
│
├── assets/
│   ├── images/        # Sample invoice images
│   └── pdfs/          # Sample invoice PDFs
│
├── output/
│   ├── text_output/   # Raw/processed OCR text from invoices
│   ├── invoices.json  # Parsed invoice records
│   ├── bad_invoices.json # Invalid/flagged invoices
│   └── to_fix.csv     # Validation issues (missing vendor, totals, etc.)
│
├── scripts/
│   ├── extract_text.py  # Extract raw text from PDFs/images
│   ├── parse_invoices.py # Parse text - structured JSON (invoices.json)
│   ├── validate.py      # Validation of parsed invoices - to_fix.csv
│   └── queries.py       # Query functions for invoices.json
|
└── chatbot.py         # Simple CLI chatbot
```

---

## Requirements
- Python 3.9+
- Install dependencies:
```bash
pip install -r requirements.txt
```

> Note: You need Tesseract OCR installed on your system (`sudo apt install tesseract-ocr` on Ubuntu).

---

## How to Run

### 1. Extract raw text
Run OCR/PDF text extraction on sample invoices:
```bash
python scripts/extract_text.py
```
Text files will be saved in `output/text_output/`.

### 2. Parse text into structured JSON
```bash
python scripts/parse_invoices.py
```
Creates `output/invoices.json` with fields:
```json
{
    "vendor": "New York, NY 12210",
    "invoice_number": "Us-001",
    "invoice_date": "2019-02-11",
    "due_date": "2019-02-26",
    "total": 145.0,
    "total_raw": "145.00",
    "source_file": "processed_invoice1.txt"
},
```

### 3. Validate parsed invoices
```bash
python validate.py
```
- Saves flagged issues to `output/to_fix.csv`
- Saves list of bad invoices to `output/bad_invoices.json`

### 4. Run chatbot
```bash
python chatbot.py
```
Example session:
```
Invoice chatbot — type 'exit' to quit.

Q: How many invoices due in 10 days
A: No invoices due in the next 10 days (relative to 2030-02-11).

Q: Total value for CPB Software
A: Total value of invoice(s) from CPB Software: $381.12

Q: List vendors with invoices over 20000 
A: Vendors with invoices over $20,000.00: 2022-09-08 ($90,000.00)

```

---

## Features
- OCR + PDF text extraction (pytesseract, pdfplumber)
- Regex + heuristics parsing (vendor, invoice no, dates, totals)
- Validation & error handling (flags bad data)
- Structured storage (`invoices.json` → DataFrame/JSON)
- Rule-based chatbot with keyword intents
- Fuzzy vendor matching & formatted money display

---

## Limitations
- Parsing accuracy depends on invoice template/OCR quality
- Limited questions (basic due date, totals, vendor totals)
- Vendor field sometimes misclassified (address/date)

---

## 👤 Author
Developed by Kriti Shrivastav.