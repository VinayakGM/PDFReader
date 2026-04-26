from __future__ import annotations

from openai import OpenAI

from app.constants import (
    GEMINI_CHAT_MODEL,
    GEMINI_EMBEDDING_MODEL,
    GEMINI_OPENAI_BASE_URL,
    GOOGLE_API_KEY,
)


openai_client = OpenAI(
    # Many OpenAI-compatible backends do not enforce an API key.
    api_key=GOOGLE_API_KEY or "not-required",
    base_url=GEMINI_OPENAI_BASE_URL,
)


def generate_embedding(chunk):
    response = openai_client.embeddings.create(
        model=GEMINI_EMBEDDING_MODEL,
        input=chunk,
    )
    print(f"response from embedding model : {response}")
    return list(response.data[0].embedding)


def embed_text(text: str) -> list[float]:
    return generate_embedding(text)


def embed_query(query: str) -> list[float]:
    return generate_embedding(query)


def generate_answer(question: str, context_blocks: list[str]) -> str:
    context_text = "\n\n---\n\n".join(context_blocks) if context_blocks else "No context found."
    prompt = (
        "You are a helpful assistant for answering questions from PDF documents.\n"
        "Use only the provided context to answer. If the answer is not in the context, "
        "say clearly that you could not find it in the uploaded PDFs.\n\n"
        f"Question:\n{question}\n\n"
        f"Context:\n{context_text}\n\n"
        "Answer:"
    )
    response = openai_client.chat.completions.create(
        model=GEMINI_CHAT_MODEL,
        messages=[{"role": "user", "content": prompt}],
    )
    return (response.choices[0].message.content or "").strip()
