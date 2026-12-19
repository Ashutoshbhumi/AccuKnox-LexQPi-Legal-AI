import hashlib
from dataclasses import dataclass, asdict

@dataclass
class LegalChunk:
    chunk_id: str
    document_id: str
    ordinal: int
    section: str
    text: str
    court: str
    date: str
    citations: list
    statutes: list
    topics: list
    def to_dict(self):
        return asdict(self)

def make_chunks(document, sections, words_per_chunk=300, overlap_words=40, min_words=30):
    if words_per_chunk <= overlap_words or overlap_words < 0:
        raise ValueError("words_per_chunk must be greater than overlap_words >= 0")
    chunks = []
    for section, content in sections.items():
        words, start = content.split(), 0
        while start < len(words):
            window = words[start:start + words_per_chunk]
            if len(window) >= min_words:
                text = " ".join(window)
                ordinal = len(chunks)
                raw = f"{document['document_id']}:{section}:{ordinal}:{text[:80]}"
                chunk_id = hashlib.sha256(raw.encode()).hexdigest()[:24]
                chunks.append(LegalChunk(chunk_id, document["document_id"], ordinal, section,
                    text, document.get("court", "UNKNOWN"), document.get("date", "unknown"),
                    document.get("citations", []), document.get("statutes", []), document.get("topics", [])))
            if start + words_per_chunk >= len(words):
                break
            start += words_per_chunk - overlap_words
    return chunks
