# rag.py - plain retrieve-then-answer baseline (test this before agent.py)
import ollama

from common import CHAT_MODEL, NUM_CTX, retrieve

DONT_KNOW = "I don't know. I couldn't find that in your documents."

SYSTEM = (
    "You answer questions using only the provided context. "
    "Never use outside knowledge for facts, names, numbers or dates. "
    f"If the context does not clearly contain the answer, reply exactly: \"{DONT_KNOW}\" "
    "Cite sources as [file:chunk]."
)


def ask(question: str) -> str:
    hits = retrieve(question, k=4)
    if not hits:                                      # nothing relevant: don't even ask the model
        return DONT_KNOW
    context = "\n\n".join(f"[{h['source']}:{h['chunk']}]\n{h['text']}" for h in hits)
    resp = ollama.chat(
        model=CHAT_MODEL,
        messages=[
            {"role": "system", "content": SYSTEM},
            {"role": "user", "content": f"Context:\n{context}\n\nQuestion: {question}"},
        ],
        options={"num_ctx": NUM_CTX, "temperature": 0.1},
    )
    return resp.message.content


if __name__ == "__main__":
    while True:
        q = input("\nQuestion (blank to quit): ").strip()
        if not q:
            break
        print(ask(q))