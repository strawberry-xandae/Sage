# agent.py - tool-calling agent with memory (Sage's brain; api.py imports SYSTEM and answer_strictly)
import re

import ollama

from common import CHAT_MODEL, NUM_CTX, retrieve

MAX_STEPS = 5
MAX_K = 8
DONT_KNOW = "I don't know. I couldn't find that in your documents."

SYSTEM = (
    "You are a research assistant with access to a private document index via the "
    "search_docs tool. For any question about facts, call search_docs first. "
    "If results are weak or incomplete, search again with different wording. "
    "Search once per topic when a question has several parts. "
    "Answer only from retrieved text and cite every fact as [file:chunk]. "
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
        k: Number of passages to return (1 to 8).

    Returns:
        Matching passages, each labelled with its source file and chunk number.
    """
    return _format(_search(query, k))


TOOLS = {"search_docs": search_docs}


def run_agent(messages: list[dict]) -> tuple[str, set[str]]:
    """Return (answer, sources), where sources are the 'file:chunk' labels searches really returned."""
    sources: set[str] = set()
    for _ in range(MAX_STEPS):
        resp = ollama.chat(
            model=CHAT_MODEL,
            messages=messages,
            tools=list(TOOLS.values()),
            options={"num_ctx": NUM_CTX, "temperature": 0.1},
        )
        msg = resp.message
        messages.append(msg)
        if not msg.tool_calls:
            return (msg.content or "").strip(), sources
        for call in msg.tool_calls:
            name = call.function.name
            args = call.function.arguments or {}
            print(f"  -> {name}({args})")
            try:
                if name == "search_docs":
                    hits = _search(**args)
                    sources.update(f"{h['source']}:{h['chunk']}" for h in hits)
                    result = _format(hits)
                else:
                    result = f"Unknown tool {name}"
            except Exception as err:
                result = f"Tool error: {err}"
            messages.append({"role": "tool", "tool_name": name, "content": result})
    return "", sources   # hit MAX_STEPS: treated as "don't know" below


def _plain_rag(question: str) -> tuple[str, set[str]]:
    """Fallback when the model skipped searching: search once ourselves, like rag.py."""
    hits = retrieve(question, k=4)
    if not hits:
        return DONT_KNOW, set()
    resp = ollama.chat(
        model=CHAT_MODEL,
        messages=[
            {"role": "system", "content": CONTEXT_SYSTEM},
            {"role": "user", "content": f"Context:\n{_format(hits)}\n\nQuestion: {question}"},
        ],
        options={"num_ctx": NUM_CTX, "temperature": 0.1},
    )
    return (resp.message.content or "").strip(), {f"{h['source']}:{h['chunk']}" for h in hits}


def _cited(answer: str) -> set[str]:
    """Pull every [file:chunk] label out of the answer, including [a.pdf:1, b.pdf:2]."""
    labels = set()
    for group in re.findall(r"\[([^\[\]]+)\]", answer):
        for part in re.split(r"[,;]", group):
            part = re.sub(r"\s+", "", part).lower()
            if re.search(r":\d+$", part):
                labels.add(part)
    return labels


def answer_strictly(messages: list[dict]) -> str:
    """Run the agent, then refuse any answer that isn't backed by a passage it actually retrieved."""
    question = messages[-1]["content"]
    answer, sources = run_agent(messages)

    if SMALL_TALK.match(question):
        return answer or "Hi! Ask me anything about your documents."

    if not sources:                      # model never searched, or searches found nothing
        answer, sources = _plain_rag(question)

    if not answer or answer.lower().startswith("i don't know"):
        return DONT_KNOW
    found = {re.sub(r"\s+", "", s).lower() for s in sources}
    if not (_cited(answer) & found):     # no citation that matches a real passage
        return DONT_KNOW
    return answer


if __name__ == "__main__":
    history = [{"role": "system", "content": SYSTEM}]
    while True:
        q = input("\nYou (blank to quit): ").strip()
        if not q:
            break
        history.append({"role": "user", "content": q})
        print("\nAgent:", answer_strictly(history))
