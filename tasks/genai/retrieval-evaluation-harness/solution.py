import math
import re
import json
from collections import Counter, defaultdict

# ---------------------------------------------------------------------------
# Corpus: list of dicts with 'doc_id', 'title', 'text'
# ---------------------------------------------------------------------------
corpus = [
    {"doc_id": "d01", "title": "Python programming", "text": "Python is a high-level programming language known for readability and simplicity."},
    {"doc_id": "d02", "title": "Machine learning basics", "text": "Machine learning is a subset of artificial intelligence that enables systems to learn from data."},
    {"doc_id": "d03", "title": "Deep learning neural networks", "text": "Deep learning uses neural networks with many layers to model complex patterns in data."},
    {"doc_id": "d04", "title": "Natural language processing", "text": "Natural language processing allows computers to understand and generate human language text."},
    {"doc_id": "d05", "title": "Information retrieval systems", "text": "Information retrieval systems find relevant documents from a large corpus given a query."},
    {"doc_id": "d06", "title": "Python data science", "text": "Python is widely used in data science for analysis, visualization, and machine learning."},
    {"doc_id": "d07", "title": "Search engine technology", "text": "Search engines use inverted indexes and ranking algorithms to retrieve relevant web pages."},
    {"doc_id": "d08", "title": "Text classification", "text": "Text classification assigns predefined categories to text documents using machine learning models."},
    {"doc_id": "d09", "title": "Word embeddings", "text": "Word embeddings represent words as dense vectors capturing semantic similarity between terms."},
    {"doc_id": "d10", "title": "BM25 ranking function", "text": "BM25 is a bag-of-words retrieval function that ranks documents based on term frequency and inverse document frequency."},
    {"doc_id": "d11", "title": "Transformer models", "text": "Transformer models use self-attention mechanisms and have revolutionized natural language processing tasks."},
    {"doc_id": "d12", "title": "Precision and recall metrics", "text": "Precision and recall are evaluation metrics used to assess the quality of information retrieval systems."},
]

# ---------------------------------------------------------------------------
# Queries and relevance judgments (qrels)
# qrels: {query_id: set of relevant doc_ids}
# ---------------------------------------------------------------------------
queries = {
    "q1": "Python programming language",
    "q2": "machine learning data",
    "q3": "information retrieval ranking",
    "q4": "natural language processing text",
    "q5": "neural network deep learning",
}

qrels = {
    "q1": {"d01", "d06"},
    "q2": {"d02", "d06", "d08"},
    "q3": {"d05", "d07", "d10", "d12"},
    "q4": {"d04", "d08", "d11"},
    "q5": {"d03", "d09", "d11"},
}

K = 5

# ---------------------------------------------------------------------------
# BM25 Retriever
# ---------------------------------------------------------------------------
def tokenize(text: str):
    return re.findall(r"[a-z0-9]+", text.lower())

# Build index
doc_tokens = [tokenize(doc["title"] + " " + doc["text"]) for doc in corpus]
doc_lens = [len(t) for t in doc_tokens]
avgdl = sum(doc_lens) / len(doc_lens)
df = Counter()
for toks in doc_tokens:
    df.update(set(toks))

N = len(corpus)

def bm25_retrieve(query: str, k: int, k1: float = 1.2, b: float = 0.75):
    """Return list of (doc_id, score, rank) tuples of length exactly k."""
    scores = defaultdict(float)
    for term in tokenize(query):
        if term not in df:
            continue
        idf = math.log((N - df[term] + 0.5) / (df[term] + 0.5) + 1.0)
        for i, toks in enumerate(doc_tokens):
            tf = toks.count(term)
            if tf == 0:
                continue
            denom = tf + k1 * (1 - b + b * doc_lens[i] / avgdl)
            scores[i] += idf * (tf * (k1 + 1)) / denom

    # Sort by score descending, then by doc_id ascending for deterministic tie-breaking
    ranked = sorted(
        range(N),
        key=lambda i: (-scores[i], corpus[i]["doc_id"])
    )
    results = []
    for rank, idx in enumerate(ranked[:k], start=1):
        results.append((corpus[idx]["doc_id"], scores[idx], rank))
    # Validate exactly k results
    if len(results) != k:
        raise ValueError(f"Retriever returned {len(results)} results, expected {k}")
    return results

# ---------------------------------------------------------------------------
# Metric functions
# ---------------------------------------------------------------------------
def precision_at_k(retrieved_ids, relevant_ids, k):
    hits = sum(1 for doc_id in retrieved_ids[:k] if doc_id in relevant_ids)
    return hits / k

def recall_at_k(retrieved_ids, relevant_ids, k):
    if not relevant_ids:
        return 0.0
    hits = sum(1 for doc_id in retrieved_ids[:k] if doc_id in relevant_ids)
    return hits / len(relevant_ids)

def mrr(retrieved_ids, relevant_ids):
    for rank, doc_id in enumerate(retrieved_ids, start=1):
        if doc_id in relevant_ids:
            return 1.0 / rank
    return 0.0

# ---------------------------------------------------------------------------
# Run evaluation
# ---------------------------------------------------------------------------
per_query = {}

for qid, query_text in queries.items():
    results = bm25_retrieve(query_text, K)
    retrieved_ids = [doc_id for doc_id, score, rank in results]

    relevant = qrels.get(qid, set())
    p = precision_at_k(retrieved_ids, relevant, K)
    r = recall_at_k(retrieved_ids, relevant, K)
    m = mrr(retrieved_ids, relevant)

    per_query[qid] = {
        "precision_at_k": round(p, 6),
        "recall_at_k": round(r, 6),
        "mrr": round(m, 6),
        "retrieved": retrieved_ids,
    }

# Macro-average
num_queries = len(per_query)
macro_p = round(sum(v["precision_at_k"] for v in per_query.values()) / num_queries, 6)
macro_r = round(sum(v["recall_at_k"] for v in per_query.values()) / num_queries, 6)
macro_m = round(sum(v["mrr"] for v in per_query.values()) / num_queries, 6)

report = {
    "per_query": per_query,
    "macro_avg": {
        "precision_at_k": macro_p,
        "recall_at_k": macro_r,
        "mrr": macro_m,
    },
    "K": K,
}

with open("report.json", "w") as f:
    json.dump(report, f, indent=2)

print("Report written to report.json")
print(f"Macro P@{K}: {macro_p}")
print(f"Macro R@{K}: {macro_r}")
print(f"Macro MRR:  {macro_m}")
