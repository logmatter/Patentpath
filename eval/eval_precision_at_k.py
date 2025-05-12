# Tiny harness for manual evaluation
from src.retriever import hybrid_search

GOLD = {
    "LLM watermarking methods": set(),
    "drone swarming computer vision": set(),
}

for q, gold in GOLD.items():
    hits = hybrid_search(q, k=10)
    found = [d for d in hits['doc_id'].tolist() if d in gold]
    denom = max(1, min(5, len(gold)))  # avoid div by zero
    p_at_5 = len([d for d in found[:5]])/denom
    print(q, "Precision@5:", round(p_at_5,2))
