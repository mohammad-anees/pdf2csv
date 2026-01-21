# =====================
# extractor/validate.py
# =====================

def validate(row: dict, schema: dict):
    return [
        field
        for field, cfg in schema.items()
        if cfg.get("required") and not row.get(field)
    ]
