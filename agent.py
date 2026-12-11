# agent.py - tool-calling agent with memory (Sage's brain; api.py imports SYSTEM and run_agent)
import re

import ollama

from common import CHAT_MODEL, NUM_CTX, retrieve

MAX_STEPS = 5
MAX_K = 8

DONT_KNOW = "I don't know based on the documents I have."

SYSTEM = (
    "You are a research assistant with access to a private document index via the "
    "search_docs tool. For any question about the documents, call search_docs first. "
    "If results are weak or incomplete, search again with different wording. "
    "Search once per topic when a question has several parts. "
    "Answer only from retrieved text and cite sources as [file:chunk]. "
    "Never fill gaps with outside knowledge. "
    "If nothing relevant is found, say you don't know. "
    "For greetings, answer briefly without searching."
)

# Used by the fallback, where no tools are offered, so it must not mention search_docs.
CONTEXT_SYSTEM = (
    "You answer questions using only the provided context. "
    "Never use outside knowledge for facts, names, numbers or dates. "
    "Cite every fact as [file:chunk], copying the labels from the context. "
    f'If the context does not clearly contain the answer, reply exactly: "{DONT_KNOW}"'
)

SMALL_TALK = re.compile(
    r"^\W*(hi|hello|hey|thanks|thank you|ty|good (morning|afternoon|evening|night)|"
    r"bye|goodbye|ok|okay|cool|nice)\W*$",
    re.I,
)


_seen: set[str] = set()  # chunk labels returned by searches during the current question


def _search(query: str, k: int = 4) -> list[dict]:
    return retrieve(query, k=max(1, min(int(k), MAX_K)))


def _format(hits: list[dict]) -> str:
    if not hits:
        return "No relevant passages found. Do not guess; tell the user you don't know."
    return "\n\n".join(
        f"[{h['source']}:{h['chunk']}] (distance {h['distance']:.2f})\n{h['text']}" for h in hits
    )


def search_docs(query: str, k: int = 4) -> str:
    """Search the private document index for passages relevant to a query.

    Args:
        query: A focused search phrase, not a full conversation.
        k: Number of passages to return.

    Returns:
        Matching passages, each labelled with its source file and chunk number.
    """
    hits = _search(query, k)
    _seen.update(f"{h['source']}:{h['chunk']}" for h in hits)
    return _format(hits)


TOOLS = {"search_docs": search_docs}


def run_agent(messages: list[dict]) -> tuple[str, set[str]]:
    """Return (answer, sources), where sources are the 'file:chunk' labels searches really returned."""
    sources = _seen
    sources.clear()
    for _ in range(MAX_STEPS):
        resp = ollama.chat(
            model=CHAT_MODEL,
            messages=messages,
            tools=list(TOOLS.values()),
            options={"num_ctx": NUM_CTX, "temperature": 0.2},
        )
        msg = resp.message
        messages.append(msg)
        if not msg.tool_calls:
            return (msg.content or "").strip(), sources
        for call in msg.tool_calls:
            fn = TOOLS.get(call.function.name)
            args = call.function.arguments or {}
            print(f"  -> {call.function.name}({args})")
            try:
                result = fn(**args) if fn else f"Unknown tool {call.function.name}"
            except Exception as err:
                result = f"Tool error: {err}"
            messages.append({"role": "tool", "tool_name": call.function.name, "content": result})
    return "Stopped: too many search steps without a final answer.", sources


def answer_strictly(messages: list[dict]) -> str:
    """Used by api.py: return an answer grounded in the documents, or DONT_KNOW."""
    question = messages[-1]["content"]
    if SMALL_TALK.match(question):
        answer, _ = run_agent(messages)
        return answer or DONT_KNOW

    answer, sources = run_agent(list(messages))
    if sources and answer and not answer.startswith("Stopped:"):
        return answer

    # Fallback: the model never searched (or the loop failed), so retrieve directly
    # and answer from the retrieved context only.
    hits = _search(question, 4)
    if not hits:
        return DONT_KNOW
    resp = ollama.chat(
        model=CHAT_MODEL,
        messages=[
            {"role": "system", "content": CONTEXT_SYSTEM},
            {"role": "user", "content": f"Context:\n{_format(hits)}\n\nQuestion: {question}"},
        ],
        options={"num_ctx": NUM_CTX, "temperature": 0.2},
    )
    return (resp.message.content or "").strip() or DONT_KNOW


if __name__ == "__main__":
    history = [{"role": "system", "content": SYSTEM}]
    while True:
        q = input("\nYou (blank to quit): ").strip()
        if not q:
            break
        history.append({"role": "user", "content": q})
        print("\nAgent:", run_agent(history)[0])