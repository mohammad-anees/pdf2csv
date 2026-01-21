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
