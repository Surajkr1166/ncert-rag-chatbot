import os
import sys
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from langchain_community.embeddings import HuggingFaceEmbeddings
from langchain_community.vectorstores import FAISS
import config


def load_vectorstore():
    embeddings = HuggingFaceEmbeddings(
        model_name=config.EMBEDDING_MODEL,
        model_kwargs={"device": "cpu"}
    )
    vectorstore = FAISS.load_local(
        config.VECTORSTORE_DIR,
        embeddings,
        allow_dangerous_deserialization=True
    )
    return vectorstore


def retrieve_chunks(query: str, vectorstore, top_k: int = config.TOP_K):
    results = vectorstore.similarity_search_with_score(query, k=top_k)
    chunks = []
    for doc, score in results:
        chunks.append({
            "text": doc.page_content,
            "filename": doc.metadata.get("filename", "Unknown"),
            "page": doc.metadata.get("page", "?"),
            "score": round(float(score), 4)
        })
    return chunks