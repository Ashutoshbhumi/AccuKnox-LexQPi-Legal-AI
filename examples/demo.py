from lexqpi.metadata import extract_metadata
from lexqpi.normalize import normalize_legal_text
from lexqpi.segment import split_sections
from lexqpi.chunk import make_chunks
from lexqpi.retrieval import BM25Retriever
from lexqpi.verification import verify_answer

sample = ("IN THE SUPREME COURT OF INDIA\nDECIDED ON 2024-02-12\n\n"
          "FACTS:\nThe applicant sought anticipatory bail under Section 438 CrPC.\n"
          "ANALYSIS:\nThe court discussed constitutional protection of personal liberty.\n"
          "ORDER:\nThe application was disposed of.")
clean = normalize_legal_text(sample)
metadata = extract_metadata(clean, "synthetic_demo.txt")
chunks = make_chunks(metadata, split_sections(clean), words_per_chunk=60, overlap_words=10, min_words=5)
results = BM25Retriever([c.to_dict() for c in chunks]).search("anticipatory bail personal liberty")
print("Metadata:", metadata)
print("Retrieved:", results)
print("Verification:", verify_answer("This source supports the proposition [P1].", results).to_dict())
