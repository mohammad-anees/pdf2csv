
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
