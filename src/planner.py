def plan(query: str):
    return [
        {"step": 1, "description": "Clarify scope and key terms from the user query."},
        {"step": 2, "description": "Run hybrid retrieval (BM25 + vectors) with rewritten queries if needed."},
        {"step": 3, "description": "Synthesize brief with inline [doc_id] citations only from retrieved passages."},
        {"step": 4, "description": "Verify groundedness; flag unsupported claims; fix and re-run if needed."}
    ]
