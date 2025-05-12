from pathlib import Path
from src.planner import plan
from src.retriever import hybrid_search
from src.writer import write_brief
from src.verifier import verify
from src.exporter import to_markdown_file, to_pdf_simple

REPORTS = Path('reports'); REPORTS.mkdir(exist_ok=True)

def run_pipeline(query: str, k=40):
    _ = plan(query)
    hits = hybrid_search(query, k=k)
    top = hits.head(12).to_dict(orient='records')
    md = write_brief(query, top)
    ver = verify(md, top)
    if any(it['status']=="unsupported" for it in ver['items']):
        md += "\n\n> Verification notes: Some lines may be weakly supported; see scores.\n"
    out_md = REPORTS / 'latest_brief.md'
    out_pdf = REPORTS / 'latest_brief.pdf'
    to_markdown_file(md, str(out_md))
    to_pdf_simple(md, str(out_pdf))
    return str(out_md), str(out_pdf), hits

if __name__ == '__main__':
    run_pipeline("LLM watermarking methods in recent patents")
