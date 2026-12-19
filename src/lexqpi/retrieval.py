import math, re
from collections import Counter, defaultdict

def tokenize(text):
    return re.findall(r"[a-z0-9]+", text.lower())

class BM25Retriever:
    # Transparent in-process baseline; use a search engine for larger corpora.
    def __init__(self, documents, k1=1.5, b=0.75):
        self.documents, self.k1, self.b = documents, k1, b
        self.tokens = [tokenize(d["text"]) for d in documents]
        self.lengths = [len(t) for t in self.tokens]
        self.avgdl = sum(self.lengths) / max(len(self.lengths), 1)
        self.df, self.tf = defaultdict(int), []
        for tokens in self.tokens:
            counts = Counter(tokens)
            self.tf.append(counts)
            for term in counts:
                self.df[term] += 1

    def search(self, query, top_k=5):
        terms, n, scored = tokenize(query), len(self.documents), []
        for i, doc in enumerate(self.documents):
            score, dl = 0.0, self.lengths[i]
            for term in terms:
                freq = self.tf[i].get(term, 0)
                if not freq:
                    continue
                idf = math.log(1 + (n - self.df[term] + 0.5) / (self.df[term] + 0.5))
                denom = freq + self.k1 * (1 - self.b + self.b * dl / max(self.avgdl, 1))
                score += idf * freq * (self.k1 + 1) / denom
            if score > 0:
                scored.append((score, doc))
        scored.sort(key=lambda x: x[0], reverse=True)
        return [{**doc, "score": score} for score, doc in scored[:top_k]]

def reciprocal_rank_fusion(*ranked_lists, k=60, top_k=10):
    scores, payload = defaultdict(float), {}
    for result_list in ranked_lists:
        for rank, item in enumerate(result_list, 1):
            key = item["chunk_id"]
            scores[key] += 1 / (k + rank)
            payload[key] = item
    return [{**payload[key], "rrf_score": scores[key]}
            for key in sorted(scores, key=scores.get, reverse=True)[:top_k]]
