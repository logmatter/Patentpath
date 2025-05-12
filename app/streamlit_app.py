import streamlit as st
from src.orchestrator import run_pipeline

st.set_page_config(page_title="PatentPath", layout="wide")
st.title("PatentPath — Agentic RAG for USPTO Briefings")

q = st.text_input("Ask a question about recent patents:", value="LLM watermarking methods")
if st.button("Generate Brief"):
    md, pdf, hits = run_pipeline(q)
    st.success("Brief generated.")
    with open(md, 'r', encoding='utf-8') as f:
        st.markdown(f.read())
    with open(pdf, 'rb') as f:
        st.download_button("Download PDF", data=f, file_name="brief.pdf", mime="application/pdf")
    st.subheader("Top Sources")
    if not hits.empty:
        st.dataframe(hits[['doc_id','title','date','url','text']])
    else:
        st.write("No sources found — try broadening your query.")
