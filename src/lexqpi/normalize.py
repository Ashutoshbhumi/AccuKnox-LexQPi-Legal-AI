import re

def normalize_legal_text(text):
    # Keep paragraph breaks: section detection depends on line structure.
    text = text.replace("\r\n", "\n").replace("\r", "\n")
    rules = [
        (r"\bu/s\s+(\d+)\b", r"under Section \1"),
        (r"\bSec\.\s*(\d+)\b", r"Section \1"),
        (r"\bs\.\s*(\d+)\b", r"Section \1"),
        (r"\br/w\b", "read with"),
        (r"\bHon['’]ble\b", "Honourable"),
        (r"[ \t]{2,}", " "),
        (r"\n[ \t]+", "\n"),
        (r"\n{3,}", "\n\n"),
    ]
    for pattern, replacement in rules:
        text = re.sub(pattern, replacement, text, flags=re.I)
    return text.strip()
