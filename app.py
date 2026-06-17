import streamlit as st
import os
import sys
import time
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from src.ingest import build_vectorstore
from src.retriever import load_vectorstore, retrieve_chunks
from src.generator import build_llm, generate_answer

st.set_page_config(page_title="NCERT Knowledge AI", page_icon="📚", layout="wide")

st.markdown("""
<style>
.main-header {
    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
    padding: 2rem;
    border-radius: 15px;
    text-align: center;
    margin-bottom: 2rem;
    color: white;
}
.stat-card {
    padding: 1.5rem;
    border-radius: 12px;
    text-align: center;
    color: white;
    font-weight: bold;
    margin-bottom: 1rem;
}
.stat-number { font-size: 2rem; font-weight: 800; }
.stat-label { font-size: 0.85rem; opacity: 0.9; }
</style>
""", unsafe_allow_html=True)

# Real PDF count from folder
pdf_files = [f for f in os.listdir("data/pdfs") if f.endswith(".pdf")]
pdf_count = len(pdf_files)

# Header
st.markdown(f"""
<div class="main-header">
    <h1>📚 NCERT Knowledge AI</h1>
    <p>RAG-powered chatbot over {pdf_count} NCERT Books — History, Geography, Political Science, Economics & Science</p>
</div>
""", unsafe_allow_html=True)

# Session state
if "vectorstore" not in st.session_state:
    st.session_state.vectorstore = None
if "llm" not in st.session_state:
    st.session_state.llm = None
if "messages" not in st.session_state:
    st.session_state.messages = []
if "last_latency" not in st.session_state:
    st.session_state.last_latency = None
if "latency_history" not in st.session_state:
    st.session_state.latency_history = []

# Stats row (latency is now REAL, calculated after first query)
col1, col2, col3 = st.columns(3)
with col1:
    st.markdown(f'<div class="stat-card" style="background:linear-gradient(135deg,#f093fb,#f5576c)"><div class="stat-number">{pdf_count}</div><div class="stat-label">NCERT Books Indexed</div></div>', unsafe_allow_html=True)
with col2:
    if st.session_state.latency_history:
        avg_latency = sum(st.session_state.latency_history) / len(st.session_state.latency_history)
        latency_display = f"{avg_latency:.1f}s"
    else:
        latency_display = "—"
    st.markdown(f'<div class="stat-card" style="background:linear-gradient(135deg,#4facfe,#00f2fe)"><div class="stat-number">{latency_display}</div><div class="stat-label">Average Response Time</div></div>', unsafe_allow_html=True)
with col3:
    st.markdown('<div class="stat-card" style="background:linear-gradient(135deg,#43e97b,#38f9d7)"><div class="stat-number">100%</div><div class="stat-label">Open Source Stack</div></div>', unsafe_allow_html=True)

# Sidebar
with st.sidebar:
    st.markdown("### ⚙️ System Info")
    st.markdown("**Embedding Model:** all-MiniLM-L6-v2")
    st.markdown("**Vector DB:** FAISS")
    st.markdown("**LLM:** LLaMA 3.1 via Groq")
    st.markdown("**Chunks:** 800 tokens | Overlap: 150")
    st.divider()

    st.markdown("### 🚀 Setup")
    if st.button("📥 Ingest PDFs", type="primary", use_container_width=True):
        with st.spinner("Processing PDFs... please wait"):
            try:
                vs = build_vectorstore()
                st.session_state.vectorstore = vs
                st.session_state.llm = build_llm()
                st.success("✅ PDFs ingested!")
            except Exception as e:
                st.error(f"Error: {e}")

    if st.button("📂 Load Vectorstore", use_container_width=True):
        with st.spinner("Loading..."):
            try:
                st.session_state.vectorstore = load_vectorstore()
                st.session_state.llm = build_llm()
                st.success("✅ Ready!")
            except Exception as e:
                st.error(f"Error: {e}")

    if st.session_state.vectorstore:
        st.success("✅ Vectorstore active")

    st.divider()
    st.markdown("### 💡 Sample Questions")
    questions = [
        "What is democracy and its features?",
        "Explain the structure of Indian Parliament",
        "What is the water cycle?",
        "What is GDP and how is it measured?"
    ]
    for q in questions:
        if st.button(q, use_container_width=True, key=f"sample_{q}"):
            st.session_state.pending_question = q

    if st.session_state.latency_history:
        st.divider()
        st.markdown("### 📊 Latency Log")
        st.caption(f"Queries answered: {len(st.session_state.latency_history)}")
        st.caption(f"Last: {st.session_state.latency_history[-1]:.2f}s")
        st.caption(f"Min: {min(st.session_state.latency_history):.2f}s | Max: {max(st.session_state.latency_history):.2f}s")

# Main chat area
left, right = st.columns([3, 2])

with left:
    st.markdown("### 💬 Ask Anything")

    for msg in st.session_state.messages:
        with st.chat_message(msg["role"]):
            st.write(msg["content"])

    prompt = st.chat_input("Ask about History, Geography, Economics, Science...")

    if "pending_question" in st.session_state:
        prompt = st.session_state.pending_question
        del st.session_state.pending_question

    if prompt:
        if not st.session_state.vectorstore:
            st.error("⚠️ Please click 'Ingest PDFs' or 'Load Vectorstore' in sidebar first!")
        else:
            st.session_state.messages.append({"role": "user", "content": prompt})
            with st.chat_message("user"):
                st.write(prompt)

            with st.chat_message("assistant"):
                with st.spinner("Thinking..."):
                    start_time = time.time()
                    chunks = retrieve_chunks(prompt, st.session_state.vectorstore)
                    result = generate_answer(prompt, chunks, st.session_state.llm)
                    elapsed = time.time() - start_time

                st.write(result["answer"])
                st.caption(f"⏱️ Response time: {elapsed:.2f}s")

                st.session_state.last_chunks = result["chunks"]
                st.session_state.last_sources = result["sources"]
                st.session_state.latency_history.append(elapsed)

            st.session_state.messages.append({"role": "assistant", "content": result["answer"]})
            st.rerun()

with right:
    st.markdown("### 📄 Retrieved Chunks")
    if "last_chunks" in st.session_state:
        for i, chunk in enumerate(st.session_state.last_chunks):
            with st.expander(f"Chunk {i+1} | {chunk['filename']} | Page {chunk['page']}"):
                st.caption(f"Similarity Score: {chunk['score']}")
                st.write(chunk["text"][:400] + "...")
        if "last_sources" in st.session_state:
            st.divider()
            st.markdown("**📚 Sources:**")
            for src in st.session_state.last_sources:
                st.caption(f"• {src}")
    else:
        st.info("Retrieved chunks will appear here after you ask a question.")