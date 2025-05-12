from typing import List, Dict

def write_brief(query: str, passages: List[Dict]) -> str:
    # Minimal template writer for demo purposes (replace with LLM if available).
    by_doc = {}
    for p in passages:
        did = p.get('doc_id') or p.get('metadata', {}).get('doc_id', 'DOC')
        by_doc.setdefault(did, []).append(p['text'])

    lines = []
    lines.append("# Executive Summary\n")
    lines.append(f"This brief addresses: {query}. Evidence is drawn from recent patents.\n")

    lines.append("# Key Insights\n")
    for doc_id, chunks in list(by_doc.items())[:6]:
        snippet = chunks[0][:240].replace('\n',' ')
        lines.append(f"- {snippet} [{doc_id}]\n")

    lines.append("# Risks & Limitations\n")
    lines.append("- The brief relies on abstracts/limited text. Some claims may require full-text review.\n")

    lines.append("# Conclusion\n")
    lines.append("The above insights summarize salient themes; see sources for details.\n")

    lines.append("\n# Sources\n")
    added = set()
    for p in passages:
        did = p.get('doc_id') or p.get('metadata', {}).get('doc_id', 'DOC')
        if did in added: 
            continue
        added.add(did)
        title = p.get('title') or (p.get('metadata', {}).get('title') if isinstance(p.get('metadata'), dict) else "")
        date = p.get('date') or (p.get('metadata', {}).get('date') if isinstance(p.get('metadata'), dict) else "")
        url = p.get('url') or (p.get('metadata', {}).get('url') if isinstance(p.get('metadata'), dict) else "")
        lines.append(f"- [{did}] {title} ({date}) — {url}\n")

    return "\n".join(lines)
