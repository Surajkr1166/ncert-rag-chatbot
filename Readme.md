# NCERT Knowledge AI — RAG Chatbot

A Retrieval-Augmented Generation (RAG) chatbot that answers questions from a corpus of 10 NCERT textbooks (each ≥200 pages) using open-source embeddings, FAISS vector search, and Groq's LLaMA 3.1 for generation.

## Architecture
PDFs → Text Extraction (PyMuPDF + Tesseract OCR) → Chunking (LangChain)

→ Embeddings (Sentence Transformers) → FAISS Vector Store

→ Retrieval (Top-K Similarity Search) → Generation (Groq LLaMA 3.1)

→ Answer with Citations

## Tech Stack

- **PDF Processing:** PyMuPDF (native text extraction)
- **OCR:** Tesseract (for scanned/image pages, auto-triggered when native text extraction yields <50 characters)
- **Chunking:** LangChain RecursiveCharacterTextSplitter (800 tokens, 150 overlap)
- **Embeddings:** sentence-transformers/all-MiniLM-L6-v2 (free, open-source, runs on CPU)
- **Vector DB:** FAISS (free, open-source, local)
- **LLM:** Groq LLaMA 3.1 8B Instant (free tier API)
- **UI:** Streamlit

## Dataset

10 NCERT textbooks (Classes 10–12), covering History, Geography, Political Science, Economics, and Science. Each PDF has ≥200 pages. Some PDFs were merged from multi-part NCERT releases (e.g., History Part 1+2+3) to meet the page count requirement.

| File | Pages |
|---|---|
| Indian Philosophy | 340 |
| Indian Society | 232 |
| Class 10 Science | 282 |
| Class 11 Economics | 201 |
| Class 11 Geography (Complete) | 248 |
| Class 11 History | 260 |
| Class 11 Political Science Part 1 | 244 |
| Class 12 Economics (Complete) | 212 |
| Class 12 History (Complete) | 441 |
| Class 12 Political Science (Complete) | 349 |

## Setup Instructions

1. Clone the repo and create a virtual environment:
python -m venv .venv

.venv\Scripts\activate

2. Install dependencies:
pip install streamlit langchain langchain-community langchain-groq langchain-text-splitters faiss-cpu sentence-transformers pymupdf pytesseract pillow python-dotenv tqdm pypdf

3. Install Tesseract OCR (Windows): download from [UB-Mannheim/tesseract](https://github.com/UB-Mannheim/tesseract/wiki), install to default path `C:\Program Files\Tesseract-OCR\`.

4. Add your Groq API key to `.env`:
GROQ_API_KEY=your_key_here

5. Place PDFs (≥10, each ≥200 pages) in `data/pdfs/`.

6. Run the app:
python -m streamlit run app.py

7. In the sidebar, click **"Ingest PDFs"** (first time) or **"Load Vectorstore"** (subsequent runs).

## Features

- Multi-document RAG over 10 large PDFs (3,000+ total pages)
- Hybrid text extraction: native PyMuPDF extraction with automatic Tesseract OCR fallback for scanned pages
- Source citations: every answer references filename + page number
- Real-time latency measurement: actual response time displayed per query, with a running min/max/average log in the sidebar
- Retrieved chunks panel: shows the top-K chunks used to generate each answer, with similarity scores
- Sample questions: one-click queries for quick testing

## Evaluation Notes

- Latency: Typical query response time is 2–5 seconds (retrieval + Groq generation), measured and displayed live in the UI.
- Explainability: All answers include source PDF name and page number.
- Reproducibility: Chunking is deterministic (fixed chunk size/overlap); embeddings are precomputed and persisted to disk via FAISS, so re-running doesn't require re-ingestion (use "Load Vectorstore").
- OCR coverage: Across the 10-PDF corpus, 34 pages required OCR fallback (scanned/image-based pages); these were successfully processed via Tesseract.

## Known Limitations

- No cross-encoder reranking implemented (optional in the challenge spec) — retrieval relies solely on FAISS similarity search.
- No formal R@k/MRR evaluation harness; latency is measured live, but relevance metrics would require a labeled query-answer test set.
- Tesseract OCR path is currently hardcoded for Windows; would need adjustment for Linux/Mac deployment.