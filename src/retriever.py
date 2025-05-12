from pathlib import Path
import pandas as pd
from rank_bm25 import BM25Okapi
import chromadb

PROC = Path('data/processed/chunks.parquet')

client = chromadb.PersistentClient(path='index')
coll = client.get_or_create_collection('patent_chunks')

# Build BM25 model on demand (simple for demo)
def bm25_search(query, k=30):
    df = pd.read_parquet(PROC)
    corpus_tokens = [t.split() for t in df['text'].tolist()]
    bm25 = BM25Okapi(corpus_tokens)
    scores = bm25.get_scores(query.split())
    df = df.copy()
    df['bm25'] = scores
    return df.sort_values('bm25', ascending=False).head(k)

def vector_search(query, k=30):
    res = coll.query(query_texts=[query], n_results=k)
    hits = []
    if res['ids']:
        for i in range(len(res['ids'][0])):
            hits.append({
                'chunk_id': res['ids'][0][i],
                'text': res['documents'][0][i],
                **res['metadatas'][0][i]
            })
    return pd.DataFrame(hits)

def hybrid_search(query, k=30):
    a = bm25_search(query, k)
    b = vector_search(query, k)
    df = pd.concat([a, b], ignore_index=True, sort=False)
    # Deduplicate by chunk_id if present, fallback to text
    if 'chunk_id' in df.columns:
        df = df.drop_duplicates(subset=['chunk_id'])
    else:
        df = df.drop_duplicates(subset=['doc_id','text'])
    # Keep simple score field for display
    df['score'] = df.get('bm25', 0).fillna(0)
    return df.head(k)
