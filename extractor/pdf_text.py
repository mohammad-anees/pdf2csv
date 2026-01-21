# =====================
# extractor/pdf_text.py
# =====================
import pdfplumber

def extract_text(path: str) -> str:
    with pdfplumber.open(path) as pdf:
        return "\n".join(page.extract_text() or "" for page in pdf.pages)