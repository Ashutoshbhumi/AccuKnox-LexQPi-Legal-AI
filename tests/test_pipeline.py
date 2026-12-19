from lexqpi.normalize import normalize_legal_text
from lexqpi.segment import split_sections
from lexqpi.chunk import make_chunks
from lexqpi.metadata import extract_metadata
from lexqpi.retrieval import BM25Retriever, reciprocal_rank_fusion
from lexqpi.verification import verify_answer

def sample_text():
    return ("IN THE SUPREME COURT OF INDIA\nDECIDED ON 2024-02-12\n"
            "FACTS:\nThe applicant sought anticipatory bail under Section 438 CrPC.\n"
            "ANALYSIS:\nThe court considered personal liberty and constitutional rights.\n"
            "ORDER:\nThe petition was disposed of.\n")

def test_normalization_preserves_paragraphs():
    result = normalize_legal_text("FACTS:\n\nu/s 438 CrPC")
    assert "\n" in result and "under Section 438" in result

def test_metadata_and_chunking():
    text = normalize_legal_text(sample_text())
    metadata = extract_metadata(text, "fixture.txt")
    chunks = make_chunks(metadata, split_sections(text), words_per_chunk=50, overlap_words=5, min_words=2)
    assert metadata["court"] == "SUPREME_COURT"
    assert chunks and all(c.document_id == metadata["document_id"] for c in chunks)

def test_retrieval():
    docs = [{"chunk_id": "a", "text": "anticipatory bail and personal liberty under criminal procedure"},
            {"chunk_id": "b", "text": "corporate insolvency resolution and creditor claims"}]
    assert BM25Retriever(docs).search("anticipatory bail", 1)[0]["chunk_id"] == "a"

def test_rrf():
    a = [{"chunk_id": "x", "text": "x"}, {"chunk_id": "y", "text": "y"}]
    b = [{"chunk_id": "y", "text": "y"}, {"chunk_id": "x", "text": "x"}]
    assert {x["chunk_id"] for x in reciprocal_rank_fusion(a, b, top_k=2)} == {"x", "y"}

def test_invalid_citation_marker():
    report = verify_answer("See [P3].", [{"chunk_id": "one"}])
    assert report.invalid_markers == ["[P3]"] and not report.grounded_markers
