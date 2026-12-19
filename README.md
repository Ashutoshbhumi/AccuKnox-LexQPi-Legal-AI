# LexQπ — Sanitized Legal Research RAG (AccuKnox Submission)

An independently implemented, runnable demonstration of a legal-research retrieval pipeline. It is designed to demonstrate engineering concepts from the candidate's Niyai Bench experience without copying employer code, private datasets, credentials, prompts, or model checkpoints.

> **Scope and honesty:** This repository is a working retrieval/ingestion baseline using synthetic sample text, SQLite and transparent BM25. It does **not** claim to contain trained InLegalBERT weights, Qdrant/Elasticsearch clusters, a cross-encoder checkpoint, or a fine-tuned Mistral model. Those are documented integration points, not bundled implementations. It is a technical demonstration, not legal advice or a production-ready legal system.

## What is implemented

- PDF/TXT ingestion (PDF support via optional PyMuPDF), text normalization and heuristic section segmentation.
- Court/date/citation/statute/topic metadata extraction.
- Overlapping chunk generation with stable document/chunk identifiers.
- SQLite persistence with parameterized SQL.
- BM25 lexical retrieval, Reciprocal Rank Fusion utility, and source-marker/overruled-authority verification checks.
- CLI for initializing, ingesting and searching a local corpus.
- Standalone AccuKnox assignment examples: REST API retrieval to SQLite, CSV validation/upsert, score visualization, and relational ticket database with constraints, indexes, joins and transactions.
- Unit tests and synthetic example document.

## Architecture

```text
PDF/TXT -> extract -> normalize -> metadata -> section split -> overlapping chunks
                                                        |
                                                        v
                                                   SQLite store
                                                        |
Question -> lexical BM25 -------------------------------+
       -> [optional dense encoder + vector DB adapter]
       -> RRF fusion -> [optional cross-encoder rerank]
       -> evidence/context -> [optional LLM generation]
       -> citation/source checks + overruled-authority warning
```

The optional production extensions are intentionally separated: dense retrieval can be connected to InLegalBERT + Qdrant; sparse retrieval can be moved to Elasticsearch BM25; reranking can use a cross-encoder; generation can call an approved Mistral endpoint. The current demo does not silently substitute a different model and pretend it is Mistral.

## Quick start (Python 3.10+)

```bash
python -m venv .venv
# Windows: .venv\\Scripts\\activate
# macOS/Linux: source .venv/bin/activate
pip install -e '.[test,pdf]'
pytest -q

lexqpi init --db data/demo.sqlite3
lexqpi ingest examples/synthetic_judgment.txt --db data/demo.sqlite3
lexqpi search "constitutional interpretation fundamental rights" --db data/demo.sqlite3
```

If the editable install is not used, run commands with `PYTHONPATH=src python -m lexqpi.cli ...`.

## AccuKnox assignment examples

```bash
python assignment_examples/api_books.py --query "machine learning"
python assignment_examples/import_students.py data/students_sample.csv
python assignment_examples/plot_scores.py data/students_sample.csv --output scores.png
python assignment_examples/ticket_db.py
```

`api_books.py` calls the public Open Library search API, so it requires internet access. The other examples run locally. CSV examples use `name,email,score` columns.

## Example API usage (library)

```python
from lexqpi.pipeline import LegalResearchPipeline

pipeline = LegalResearchPipeline("data/legal.sqlite3")
print(pipeline.ingest("examples/synthetic_judgment.txt"))
results = pipeline.search("fundamental rights constitutional interpretation", top_k=5)
for result in results:
    print(result["chunk_id"], result["score"], result["text"][:300])
```

## Evaluation and limitations

The tests cover normalization/segmentation, chunking, metadata extraction, retrieval ranking, RRF and citation-marker validation. These are software correctness tests, **not** evidence of legal accuracy, retrieval nDCG, hallucination rate, or production latency. A meaningful benchmark requires a separately curated, licensed, human-labelled evaluation set. Never use private company data in this repository without written authorization.

## Repository layout

- `src/lexqpi/` — ingestion, metadata, chunking, storage, retrieval and verification modules.
- `examples/` — synthetic judgment and demo.
- `assignment_examples/` — standalone Python/database examples for Assignment 1.
- `tests/` — automated tests.
- `docs/` — architecture and submission notes.

## Candidate checklist before sharing

1. Run the commands above on your own machine and understand every module.
2. Replace candidate/contact placeholders only with details you choose to publish.
3. Add your own GitHub URL after pushing this folder to a repository.
4. Confirm that the project description matches what you personally implemented and can explain.
5. Keep employer code/data, proprietary prompts, API keys and checkpoints out of the public repository.
