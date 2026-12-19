from .ingest import extract_text
from .metadata import extract_metadata
from .normalize import normalize_legal_text
from .segment import split_sections
from .chunk import make_chunks
from .store import SQLiteStore
from .retrieval import BM25Retriever

class LegalResearchPipeline:
    def __init__(self, db_path="data/lexqpi.sqlite3"):
        self.store = SQLiteStore(db_path)

    def ingest(self, path):
        text = normalize_legal_text(extract_text(path))
        metadata = extract_metadata(text, path)
        chunks = make_chunks(metadata, split_sections(text))
        self.store.add_document(metadata, chunks)
        return {"document_id": metadata["document_id"], "chunks_added": len(chunks),
                "court": metadata["court"], "date": metadata["date"]}

    def search(self, query, top_k=5):
        return BM25Retriever(self.store.all_chunks()).search(query, top_k)
