import json
import math
import re
from collections import defaultdict

# ---------------------------------------------------------------------------
# Corpus
# ---------------------------------------------------------------------------
corpus = [
    {"doc_id": "d01", "text": "quantum mechanics wave particle duality", "category": "science", "year": 2020},
    {"doc_id": "d02", "text": "machine learning neural network deep learning", "category": "tech", "year": 2021},
    {"doc_id": "d03", "text": "ancient rome history empire julius caesar", "category": "history", "year": 2020},
    {"doc_id": "d04", "text": "relativity einstein space time physics", "category": "science", "year": 2022},
    {"doc_id": "d05", "text": "python programming language software", "category": "tech", "year": 2020},
    {"doc_id": "d06", "text": "world war two history europe battle", "category": "history", "year": 2021},
    {"doc_id": "d07", "text": "biology genetics dna evolution darwin", "category": "science", "year": 2021},
    {"doc_id": "d08", "text": "cloud computing distributed systems kubernetes", "category": "tech", "year": 2022},
    {"doc_id": "d09", "text": "medieval history knights crusades castle", "category": "history", "year": 2022},
    {"doc_id": "d10", "text": "astronomy telescope stars galaxy universe", "category": "science", "year": 2023},
    {"doc_id": "d11", "text": "cybersecurity encryption blockchain network", "category": "tech", "year": 2023},
    {"doc_id": "d12", "text": "renaissance art history painting sculpture", "category": "history", "year": 2023},
]

# ---------------------------------------------------------------------------
# Simple bag-of-words embedding
# ---------------------------------------------------------------------------
def tokenize(text: str):
    return re.findall(r"[a-z0-9]+", text.lower())

# Build vocabulary
all_tokens = set()
for doc in corpus:
    all_tokens.update(tokenize(doc["text"]))
vocab = sorted(all_tokens)
vocab_index = {w: i for i, w in enumerate(vocab)}
DIM = len(vocab)

def embed(text: str):
    vec = [0.0] * DIM
    for tok in tokenize(text):
        if tok in vocab_index:
            vec[vocab_index[tok]] += 1.0
    # L2-normalize
    norm = math.sqrt(sum(x * x for x in vec))
    if norm > 0:
        vec = [x / norm for x in vec]
    return vec

# Pre-compute document embeddings
doc_embs = {doc["doc_id"]: embed(doc["text"]) for doc in corpus}

# ---------------------------------------------------------------------------
# Dot-product similarity
# ---------------------------------------------------------------------------
def dot(a, b):
    return sum(x * y for x, y in zip(a, b))

# ---------------------------------------------------------------------------
# Metadata filter helper
# ---------------------------------------------------------------------------
def passes_filter(doc, filt):
    """Return True if doc metadata matches all key-value pairs in filt."""
    if filt is None:
        return True
    for key, value in filt.items():
        if doc.get(key) != value:
            return False
    return True

# ---------------------------------------------------------------------------
# Core batch retrieval function
# ---------------------------------------------------------------------------
def batch_retrieve(query_embs, filters=None):
    """
    Parameters
    ----------
    query_embs : list of embedding vectors
    filters    : dict | None  -> broadcast to all queries
                 list of dict -> one filter per query (must match length)

    Returns
    -------
    list of lists of (doc_id, score) sorted desc score, asc doc_id on ties
    """
    # --- Disambiguate filter shape (skill pattern) ---
    if isinstance(filters, list):
        if len(filters) != len(query_embs):
            raise ValueError(
                f"filters length {len(filters)} must match queries {len(query_embs)}"
            )
        per_query_filters = filters
    else:
        per_query_filters = [filters] * len(query_embs)

    results = []
    for q_emb, filt in zip(query_embs, per_query_filters):
        # Filter candidates BEFORE scoring
        candidates = [doc for doc in corpus if passes_filter(doc, filt)]
        scored = []
        for doc in candidates:
            score = dot(q_emb, doc_embs[doc["doc_id"]])
            scored.append((doc["doc_id"], score))
        # Sort: descending score, ascending doc_id for ties
        scored.sort(key=lambda x: (-x[1], x[0]))
        results.append(scored)
    return results

# ---------------------------------------------------------------------------
# Query embeddings (6 queries)
# ---------------------------------------------------------------------------
query_texts = [
    "quantum physics science",
    "history ancient empire",
    "machine learning tech",
    "stars universe astronomy",
    "programming software python",
    "history medieval knights",
]
query_embs = [embed(qt) for qt in query_texts]

# ---------------------------------------------------------------------------
# Scenario 1: Broadcast a single filter dict
# ---------------------------------------------------------------------------
broadcast_filter = {"category": "science"}
broadcast_results = batch_retrieve(query_embs, filters=broadcast_filter)

# ---------------------------------------------------------------------------
# Scenario 2: Per-query list of filter dicts
# ---------------------------------------------------------------------------
per_query_filters = [
    {"category": "science"},
    {"category": "history"},
    {"category": "tech"},
    {"category": "science", "year": 2023},
    {"category": "tech", "year": 2020},
    {"category": "history", "year": 2022},
]
per_query_results = batch_retrieve(query_embs, filters=per_query_filters)

# ---------------------------------------------------------------------------
# Scenario 3: Mismatched list -> capture ValueError
# ---------------------------------------------------------------------------
error_message = ""
try:
    bad_filters = [{"category": "science"}, {"category": "tech"}]  # length 2 != 6
    batch_retrieve(query_embs, filters=bad_filters)
except ValueError as e:
    error_message = str(e)

# ---------------------------------------------------------------------------
# Write results.json
# ---------------------------------------------------------------------------
output = {
    "broadcast": [[[doc_id, score] for doc_id, score in qr] for qr in broadcast_results],
    "per_query":  [[[doc_id, score] for doc_id, score in qr] for qr in per_query_results],
    "error_message": error_message,
}

with open("results.json", "w") as f:
    json.dump(output, f, indent=2)

print("Wrote results.json")
