# =====================
# extractor/fields.py
# =====================
FIELDS = {
    "pdf_name": {"required": True, "source": "meta"},
    "service": {
        "required": False,
        "patterns": [
            "Service\\s*[:]?\\s*([A-Za-z0-9\\-\\s/]+)",
            "Type of Service\\s*[:]?\\s*([A-Za-z0-9\\-\\s/]+)",
        ],
    },
    "final_tag": {
        "required": False,
        "patterns": [
            "Final\\s*Tag\\s*[:#]?\\s*([A-Za-z0-9\\-]+)",
            "Tag\\s*#?\\s*([A-Za-z0-9\\-]+)",
        ],
    },
    "set_pressure": {
        "required": False,
        "patterns": [
            "Set\\s*Pressure\\s*[:]?\\s*([0-9]+\\s*(?:PSI|psig|bar)?)",
            "Pressure\\s*Set\\s*At\\s*[:]?\\s*([0-9]+\\s*(?:PSI|psig|bar)?)",
        ],
        "post": lambda x: x.strip(),
    },
}
