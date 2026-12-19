from pathlib import Path

def extract_text(path):
    path = Path(path)
    if path.suffix.lower() == ".txt":
        return path.read_text(encoding="utf-8", errors="replace")
    if path.suffix.lower() == ".pdf":
        try:
            import fitz
        except ImportError as exc:
            raise RuntimeError("Install PDF support with: pip install pymupdf") from exc
        with fitz.open(path) as pdf:
            return "\n\n".join(page.get_text("text") for page in pdf)
    raise ValueError("Supported formats are PDF and TXT.")
