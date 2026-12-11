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


<<<<<<< HEAD
_seen: set[str] = set()  # chunk labels returned by searches during the current question
=======
# Citation clean-up: keep only [file:chunk] labels that a search really returned.
BRACKET = re.compile(r"\[([^\[\]]*?:\s*(?:chunk\s*)?\d+[^\[\]]*)\]", re.I)
ITEM = re.compile(r"([^\[\],;]+?)\s*:\s*(?:chunk\s*)?(\d+)", re.I)
CITED = re.compile(r"\[[^\[\]]+:\d+\]")

_seen: list[str] = []  # chunk labels returned by searches during the current question, in order


def fix_citations(answer: str, labels: list[str]) -> str:
    """Drop citations that were never retrieved; add a Sources line if none are left."""
    if not answer or answer.startswith(DONT_KNOW) or answer.startswith("Stopped:"):
        return answer
    valid = {l.lower(): l for l in labels}

    def repl(m):
        kept: list[str] = []
        for f, c in ITEM.findall(m.group(1)):
            real = valid.get(f"{f.strip()}:{c}".lower())
            if real and f"[{real}]" not in kept:
                kept.append(f"[{real}]")
        return " ".join(kept)

    answer = re.sub(r"\[([^\[\]:]+?),\s*chunk\s*(\d+)\]", r"[\1:\2]", answer, flags=re.I)  # [f, chunk 3] -> [f:3]
    cleaned = BRACKET.sub(repl, answer)
    cleaned = re.sub(r"[ \t]{2,}", " ", cleaned)
    cleaned = re.sub(r"[ \t]+([.,;:!?])", r"\1", cleaned).strip()
    if labels and not CITED.search(cleaned):
        cleaned += "\n\nSources: " + " ".join(f"[{l}]" for l in labels[:3])
    return cleaned
>>>>>>> 204910b (Update Sage repository files)


def _search(query: str, k: int = 4) -> list[dict]:
    return retrieve(query, k=max(1, min(int(k), MAX_K)))


def _format(hits: list[dict]) -> str:
    if not hits:
        return "No relevant passages found. Do not guess; tell the user you don't know."
    return "\n\n".join(f"[{h['source']}:{h['chunk']}]\n{h['text']}" for h in hits)


def search_docs(query: str, k: int = 4) -> str:
    """Search the private document index for passages relevant to a query.

    Args:
        query: A focused search phrase, not a full conversation.
        k: Number of passages to return.

    Returns:
        Matching passages, each labelled with its source file and chunk number.
    """
    hits = _search(query, k)
<<<<<<< HEAD
    _seen.update(f"{h['source']}:{h['chunk']}" for h in hits)
=======
    for h in hits:
        label = f"{h['source']}:{h['chunk']}"
        if label not in _seen:
            _seen.append(label)
>>>>>>> 204910b (Update Sage repository files)
    return _format(hits)


TOOLS = {"search_docs": search_docs}


def run_agent(messages: list[dict]) -> tuple[str, list[str]]:
    """Return (answer, sources), where sources are the 'file:chunk' labels searches really returned."""
<<<<<<< HEAD
    sources = _seen
    sources.clear()
=======
    _seen.clear()
>>>>>>> 204910b (Update Sage repository files)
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
            return fix_citations((msg.content or "").strip(), list(_seen)), list(_seen)
        for call in msg.tool_calls:
            fn = TOOLS.get(call.function.name)
            args = call.function.arguments or {}
            print(f"  -> {call.function.name}({args})")
            try:
                result = fn(**args) if fn else f"Unknown tool {call.function.name}"
            except Exception as err:
                result = f"Tool error: {err}"
            messages.append({"role": "tool", "tool_name": call.function.name, "content": result})
<<<<<<< HEAD
    return "Stopped: too many search steps without a final answer.", sources
=======
    return "Stopped: too many search steps without a final answer.", list(_seen)
>>>>>>> 204910b (Update Sage repository files)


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
<<<<<<< HEAD
=======
    labels = [f"{h['source']}:{h['chunk']}" for h in hits]
>>>>>>> 204910b (Update Sage repository files)
    resp = ollama.chat(
        model=CHAT_MODEL,
        messages=[
            {"role": "system", "content": CONTEXT_SYSTEM},
            {"role": "user", "content": f"Context:\n{_format(hits)}\n\nQuestion: {question}"},
        ],
        options={"num_ctx": NUM_CTX, "temperature": 0.2},
    )
<<<<<<< HEAD
    return (resp.message.content or "").strip() or DONT_KNOW
=======
    return fix_citations((resp.message.content or "").strip(), labels) or DONT_KNOW
>>>>>>> 204910b (Update Sage repository files)


if __name__ == "__main__":
    history = [{"role": "system", "content": SYSTEM}]
    while True:
        q = input("\nYou (blank to quit): ").strip()
        if not q:
            break
        history.append({"role": "user", "content": q})
        print("\nAgent:", run_agent(history)[0])