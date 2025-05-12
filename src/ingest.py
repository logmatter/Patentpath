import os, json, re
from pathlib import Path
import pandas as pd
from sentence_transformers import SentenceTransformer
import chromadb
from chromadb.utils import embedding_functions

RAW_DIR = Path('data/raw')
PROC_DIR = Path('data/processed')
INDEX_DIR = Path('index')
PROC_DIR.mkdir(parents=True, exist_ok=True)
INDEX_DIR.mkdir(parents=True, exist_ok=True)

MODEL_NAME = "sentence-transformers/all-MiniLM-L6-v2"

def simple_sent_split(text: str):
    # Basic sentence splitter as fallback (period, question, exclamation)
    parts = re.split(r'(?<=[.!?])\s+', text.strip())
    return [p.strip() for p in parts if p.strip()]

def chunk_text(text: str, max_tokens=180, overlap=40):
    sents = simple_sent_split(text)
    chunks, cur = [], []
    cur_len = 0
    for s in sents:
        n = max(1, len(s.split()))
        if cur_len + n > max_tokens:
            if cur:
                chunks.append(' '.join(cur))
            # overlap
            ov = ' '.join(' '.join(cur).split()[-overlap:]) if cur else ''
            cur = ([ov, s] if ov else [s])
            cur_len = len(' '.join(cur).split())
        else:
            cur.append(s)
            cur_len += n
    if cur:
        chunks.append(' '.join(cur))
    return [c.strip() for c in chunks if c.strip()]

def load_raw():
    csv = RAW_DIR / 'patents.csv'
    if not csv.exists():
        raise FileNotFoundError("Missing data/raw/patents.csv. Use the starter CSV included in this repo.")
    df = pd.read_csv(csv)
    rows = df.to_dict(orient='records')
    return rows

def build_index():
    rows = load_raw()
    out_rows = []
    for r in rows:
        text = (str(r.get('abstract','')) + '\\n' + str(r.get('claims_excerpt',''))).strip()
        chunks = chunk_text(text)
        for i, ch in enumerate(chunks):
            out_rows.append({
                'doc_id': r['id'],
                'chunk_id': f"{r['id']}-{i}",
                'title': r.get('title',''),
                'date': r.get('date',''),
                'url': r.get('url',''),
                'text': ch,
                'CPC': r.get('CPC','')
            })
    df_chunks = pd.DataFrame(out_rows)
    df_chunks.to_parquet(PROC_DIR / 'chunks.parquet', index=False)

    # Build Chroma index
    client = chromadb.PersistentClient(path=str(INDEX_DIR))
    embedder = embedding_functions.SentenceTransformerEmbeddingFunction(model_name=MODEL_NAME)
    coll = client.get_or_create_collection(name="patent_chunks", embedding_function=embedder)

    # clear old
    try:
        ids = coll.get()['ids']
        if ids:
            coll.delete(ids=ids)
    except Exception:
        pass

    coll.add(
        ids=df_chunks['chunk_id'].tolist(),
        documents=df_chunks['text'].tolist(),
        metadatas=df_chunks[['doc_id','title','date','url']].to_dict(orient='records')
    )
    print(f"Indexed {len(df_chunks)} chunks from {len(rows)} documents.")

if __name__ == '__main__':
    build_index()
