import os
import sys
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from langchain_groq import ChatGroq
from langchain_core.messages import HumanMessage, SystemMessage
import config


def build_llm():
    return ChatGroq(
        api_key=config.GROQ_API_KEY,
        model_name="llama-3.1-8b-instant",
        temperature=0.2,
        max_tokens=1024
    )


def generate_answer(query: str, chunks: list, llm) -> dict:
    context_parts = []
    for i, chunk in enumerate(chunks):
        context_parts.append(
            f"[Source {i+1}: {chunk['filename']}, Page {chunk['page']}]\n{chunk['text']}"
        )
    context = "\n\n---\n\n".join(context_parts)

    system_prompt = """You are a helpful AI assistant that answers questions based strictly on the provided context.
- Answer ONLY from the provided context
- Always cite sources as (filename, Page X)
- If answer not found, say "I couldn't find this in the provided documents"
- Be concise and accurate"""

    user_prompt = f"""Context:
{context}

Question: {query}

Answer with citations:"""

    messages = [
        SystemMessage(content=system_prompt),
        HumanMessage(content=user_prompt)
    ]

    response = llm.invoke(messages)
    sources = list({f"{c['filename']} (Page {c['page']})" for c in chunks})

    return {
        "answer": response.content,
        "sources": sources,
        "chunks": chunks
    }