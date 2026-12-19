import re, hashlib
from pathlib import Path

COURTS = {
 "SUPREME_COURT": [r"SUPREME COURT OF INDIA", r"IN THE SUPREME COURT"],
 "DELHI_HIGH_COURT": [r"DELHI HIGH COURT", r"HIGH COURT OF DELHI"],
 "BOMBAY_HIGH_COURT": [r"BOMBAY HIGH COURT", r"HIGH COURT OF JUDICATURE AT BOMBAY"],
 "MADRAS_HIGH_COURT": [r"MADRAS HIGH COURT", r"HIGH COURT OF JUDICATURE AT MADRAS"],
 "CALCUTTA_HIGH_COURT": [r"CALCUTTA HIGH COURT", r"HIGH COURT AT CALCUTTA"],
}
CITATIONS = [r"\(\d{4}\)\s+\d+\s+SCC\s+\d+", r"AIR\s+\d{4}\s+SC\s+\d+", r"\d{4}\s+SCC\s+OnLine\s+[A-Z]+\s+\d+"]
STATUTES = {
 "Constitution of India": r"Constitution of India|Article\s+\d+",
 "Indian Penal Code": r"Indian Penal Code|\bIPC\b",
 "Code of Criminal Procedure": r"Code of Criminal Procedure|\bCrPC\b",
 "Indian Contract Act": r"Indian Contract Act|Contract Act",
 "Negotiable Instruments Act": r"Negotiable Instruments Act|\bNI Act\b",
}
TOPICS = {
 "constitutional": ("fundamental right", "constitution", "article"),
 "criminal": ("bail", "accused", "offence", "conviction"),
 "contract": ("contract", "agreement", "consideration", "breach"),
 "cheque_dishonour": ("section 138", "cheque", "dishonour"),
}

def extract_metadata(text, source_name):
    header = text[:5000].upper()
    court = next((name for name, pats in COURTS.items() if any(re.search(p, header) for p in pats)), "UNKNOWN")
    date = "unknown"
    for pat in (r"\b\d{4}-\d{2}-\d{2}\b", r"\b\d{1,2}\s+(?:January|February|March|April|May|June|July|August|September|October|November|December)\s+\d{4}\b"):
        m = re.search(pat, text[:6000], re.I)
        if m:
            date = m.group(0)
            break
    citations = sorted({m.group(0) for p in CITATIONS for m in re.finditer(p, text, re.I)})
    statutes = [name for name, pat in STATUTES.items() if re.search(pat, text, re.I)]
    low = text.lower()
    topics = [name for name, terms in TOPICS.items() if sum(t in low for t in terms) >= 2]
    doc_id = hashlib.sha256((Path(source_name).name + "\0" + text[:1000]).encode()).hexdigest()[:20]
    return {"document_id": doc_id, "source_name": Path(source_name).name, "court": court,
            "date": date, "citations": citations, "statutes": statutes, "topics": topics or ["general"]}
