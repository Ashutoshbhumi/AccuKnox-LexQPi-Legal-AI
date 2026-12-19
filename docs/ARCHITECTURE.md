# Architecture and design notes

## Request lifecycle

1. **Ingestion:** read a text file or digitally-readable PDF. Scanned-PDF OCR is not included in this starter.
2. **Normalization:** remove extraction noise conservatively while retaining paragraph boundaries.
3. **Metadata:** extract likely court, date, citations, statute references and subject tags with explainable heuristics. These fields are best-effort and require validation on real corpora.
4. **Segmentation/chunking:** detect common judgment headings and create overlapping chunks. Heuristic boundaries may need court-specific tuning.
5. **Persistence:** store document and chunk records in SQLite using parameterized statements.
6. **Retrieval:** BM25 baseline returns lexical matches. `reciprocal_rank_fusion` is provided to combine independent ranked lists when a dense retriever is plugged in.
7. **Verification:** check whether `[P1]`-style references point to supplied passages and flag retrieved material marked overruled. This is a guardrail, not a proof of factual correctness.

## Production adapter boundaries

| Concern | Demonstration | Production extension |
|---|---|---|
| Dense embeddings | Not bundled | InLegalBERT encoder + Qdrant |
| Sparse retrieval | In-process BM25 | Elasticsearch BM25 |
| Fusion | RRF helper | Fuse Qdrant + Elasticsearch result lists |
| Reranking | Not bundled | Legal cross-encoder, evaluated on labelled pairs |
| Generation | Not bundled | Approved Mistral 7B serving endpoint |
| Case treatment | Basic metadata field | Curated treatment/overruling graph and authoritative updates |
| Evaluation | Unit tests | Human-labelled legal benchmark: nDCG@10, Recall@100, citation precision, refusal quality and latency |

## Security and privacy

- No secrets are stored in source files.
- SQL uses bound parameters.
- Uploaded documents are not sent to external model APIs by this baseline.
- Do not ingest privileged, confidential or personal data unless the deployment has appropriate authorization, access controls, retention policy and audit logging.
