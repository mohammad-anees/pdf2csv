# pdf2csv – Local PDF Field Extraction CLI

# =====================
# Repo Structure
# =====================
# pdf2csv/
# ├── extractor/
# │   ├── __init__.py
# │   ├── pdf_text.py
# │   ├── normalize.py
# │   ├── fields.py
# │   ├── extractors.py
# │   └── validate.py
# ├── writer.py
# ├── worker.py
# ├── cli.py
# ├── pyproject.toml
# └── README.md


# =====================
# extractor/pdf_text.py
# =====================
import pdfplumber

def extract_text(path: str) -> str:
    with pdfplumber.open(path) as pdf:
        return "\n".join(page.extract_text() or "" for page in pdf.pages)


# =====================
# extractor/normalize.py
# =====================
import re

def normalize(text: str) -> str:
    text = text.replace("\xa0", " ")
    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r"\n{2,}", "\n", text)
    return text.strip()


# =====================
# extractor/fields.py
# =====================
FIELDS = {
    "pdf_name": {
        "required": True,
        "source": "meta"
    },
    "invoice_number": {
        "required": True,
        "patterns": [
            r"Invoice\s*(?:Number|No\.?)\s*[:#]?\s*([A-Z0-9\-]+)",
            r"INV[-\s]?([0-9]+)"
        ]
    },
    "invoice_date": {
        "required": True,
        "patterns": [
            r"Invoice Date\s*[:]?\s*([0-9]{2}/[0-9]{2}/[0-9]{4})",
            r"Date\s*[:]?\s*([0-9]{4}-[0-9]{2}-[0-9]{2})"
        ]
    },
    "total_amount": {
        "required": True,
        "patterns": [
            r"Total\s*Amount\s*[:$]?\s*([0-9,]+\.\d{2})",
            r"Amount Due\s*[:$]?\s*([0-9,]+\.\d{2})"
        ],
        "post": lambda x: x.replace(",", "")
    }
}


# =====================
# extractor/extractors.py
# =====================
import re

def extract_fields(text: str, schema: dict, meta: dict):
    result = {}

    for field, cfg in schema.items():
        if cfg.get("source") == "meta":
            result[field] = meta.get(field)
            continue

        value = None
        for pattern in cfg.get("patterns", []):
            m = re.search(pattern, text, re.IGNORECASE)
            if m:
                value = m.group(1)
                break

        if value and "post" in cfg:
            value = cfg["post"](value)

        result[field] = value

    return result


# =====================
# extractor/validate.py
# =====================

def validate(row: dict, schema: dict):
    return [
        field
        for field, cfg in schema.items()
        if cfg.get("required") and not row.get(field)
    ]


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


# =====================
# worker.py
# =====================
from pathlib import Path
from extractor.pdf_text import extract_text
from extractor.normalize import normalize
from extractor.extractors import extract_fields
from extractor.validate import validate
from extractor.fields import FIELDS


def process_pdf(path: str):
    text = normalize(extract_text(path))

    data = extract_fields(
        text,
        FIELDS,
        meta={"pdf_name": Path(path).name}
    )

    errors = validate(data, FIELDS)
    data["error_fields"] = ";".join(errors)
    return data, errors


# =====================
# cli.py
# =====================
import typer
from multiprocessing import Pool, cpu_count
from pathlib import Path
from writer import CSVWriter
from worker import process_pdf
from extractor.fields import FIELDS
from tqdm import tqdm

app = typer.Typer()

@app.command()
def extract(
    input_dir: Path,
    out: Path = Path("output.csv"),
    workers: int = max(cpu_count() - 1, 1),
    limit: int = None
):
    pdfs = list(input_dir.glob("*.pdf"))
    if limit:
        pdfs = pdfs[:limit]

    writer = CSVWriter(out, list(FIELDS.keys()) + ["error_fields"])

    with Pool(processes=workers) as pool:
        for data, _ in tqdm(pool.imap_unordered(process_pdf, pdfs), total=len(pdfs)):
            writer.write(data)

if __name__ == "__main__":
    app()


# =====================
# pyproject.toml
# =====================
# [project]
# name = "pdf2csv"
# version = "0.1.0"
# dependencies = [
#   "pdfplumber",
#   "typer",
#   "tqdm"
# ]


# =====================
# README.md
# =====================
# pdf2csv

Local CLI tool to extract structured fields from digital PDFs into CSV.

## Install
```
pip install -r requirements.txt
```

## Run
```
python cli.py extract ./pdfs --out output.csv --workers 6
