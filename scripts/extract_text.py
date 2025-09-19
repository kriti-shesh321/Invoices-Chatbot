import os
import cv2
import pytesseract
import pdfplumber
import pandas as pd

# Input folders
pdf_dir = "assets/pdfs"
img_dir = "assets/images"

# Output folder
out_dir = "output/text_output"
os.makedirs(out_dir, exist_ok=True)

results = []

def run_ocr_image(path):
    """Run OCR on an image file with pytesseract."""
    img = cv2.imread(path)
    if img is None:
        return ""
    return pytesseract.image_to_string(img)

def run_pdfplumber(path):
    """Extract text from a text-based PDF with pdfplumber."""
    try:
        with pdfplumber.open(path) as pdf:
            text = ""
            for page in pdf.pages:
                page_text = page.extract_text()
                if page_text:
                    text += page_text + "\n"
            return text.strip()
    except Exception:
        return ""

def save_text(output_path, text):
    """Save extracted text to file."""
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    with open(output_path, "w", encoding="utf-8") as f:
        f.write(text)


if os.path.exists(pdf_dir):
    for f in os.listdir(pdf_dir):
        path = os.path.join(pdf_dir, f)
        text = run_pdfplumber(path)

        name, _ = os.path.splitext(f)
        out_path = os.path.join(out_dir, f"processed_{name}.txt")
        save_text(out_path, text)

        results.append({
            "file": f,
            "type": "pdf",
            "chars": len(text),
            "words": len(text.split()),
            "snippet": text[:200].replace("\n", " ")
        })


if os.path.exists(img_dir):
    for f in os.listdir(img_dir):
        path = os.path.join(img_dir, f)
        text = run_ocr_image(path)

        name, _ = os.path.splitext(f)
        out_path = os.path.join(out_dir, f"processed_{name}.txt")
        save_text(out_path, text)

        results.append({
            "file": f,
            "type": "image",
            "chars": len(text),
            "words": len(text.split()),
            "snippet": text[:200].replace("\n", " ")
        })


# # comaprison table
# df = pd.DataFrame(results)
# comparison_path = os.path.join(out_dir, "comparison.txt")
# with open(comparison_path, "w", encoding="utf-8") as f:
#     f.write(df.to_string(index=False))

# print("Processing complete!")
# print(f"Comparison table saved to {comparison_path}")