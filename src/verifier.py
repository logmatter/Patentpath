from rapidfuzz import fuzz

THRESHOLD = 30  # simple token overlap proxy

def groundedness_score(sentence: str, support_texts: list) -> int:
    if not support_texts:
        return 0
    return max(fuzz.token_set_ratio(sentence, t) for t in support_texts)

def verify(draft_md: str, passages: list) -> dict:
    # Very simple verification: lines with [doc_id] get checked for overlap
    report = []
    by_doc = {}
    for p in passages:
        did = p.get('doc_id') or p.get('metadata', {}).get('doc_id', 'DOC')
        by_doc.setdefault(did, []).append(p['text'])

    for line in draft_md.splitlines():
        if '[' in line and ']' in line:
            ids = []
            tmp = line
            # collect simple [ID] patterns
            while '[' in tmp and ']' in tmp:
                start = tmp.find('[')
                end = tmp.find(']', start)
                if end > start >= 0:
                    ids.append(tmp[start+1:end])
                    tmp = tmp[end+1:]
                else:
                    break
            supports = []
            for did in ids:
                supports.extend(by_doc.get(did, []))
            score = groundedness_score(line, supports)
            report.append({"sentence": line.strip(), "score": int(score), "status": "supported" if score >= THRESHOLD else "unsupported"})
    return {"items": report}
