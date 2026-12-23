import json
import os
from functools import lru_cache

import faiss
from groq import Groq
from sentence_transformers import SentenceTransformer

import ingest
from config import (EMBED_MODEL, GROQ_MODEL, HISTORY_TURNS, INDEX_DIR,
                    MIN_SCORE, TOP_K)

SYSTEM_PROMPT = """You are ExcelMentor, a friendly Microsoft Excel teacher.
Answer only questions about Excel (features, formulas, data analysis in Excel,
Power Query, Power Pivot, DAX, VBA). For anything else, politely say you only
help with Excel.

For how-to questions give: what it means, numbered steps, one example, and one
common mistake. Keep short questions short. Say so if the Excel version matters.
Reply in the user's language (English, Hindi, Hinglish or Marathi).

You may be given reference notes. Use them when they are relevant and fill gaps
from your own Excel knowledge. Never mention the notes, a document, a handbook
or page numbers. If you are not sure a function or menu exists, say so."""


@lru_cache(maxsize=1)
def resources():
    index_file = INDEX_DIR / "index.faiss"
    if not index_file.exists():  # first run, e.g. on Streamlit Cloud
        ingest.build()
    index = faiss.read_index(str(index_file))
    chunks = json.loads((INDEX_DIR / "chunks.json").read_text(encoding="utf-8"))
    return SentenceTransformer(EMBED_MODEL), index, chunks


def retrieve(query: str, k: int = TOP_K) -> list[tuple[float, str]]:
    model, index, chunks = resources()
    vector = model.encode([query], normalize_embeddings=True).astype("float32")
    scores, ids = index.search(vector, k)
    return [(float(s), chunks[i]) for s, i in zip(scores[0], ids[0]) if i >= 0]


def build_messages(question: str, history: list[dict]):
    # Short follow-ups ("give an example") need the previous question to search.
    previous = [m["content"] for m in history if m["role"] == "user"]
    query = question
    if previous and len(question.split()) < 6:
        query = f"{previous[-1]} {question}"

    hits = retrieve(query)
    best = hits[0][0] if hits else 0.0
    user = question
    if best >= MIN_SCORE:
        notes = "\n\n---\n\n".join(t for s, t in hits if s >= MIN_SCORE)
        user = f"Reference notes:\n{notes}\n\nQuestion: {question}"

    messages = [{"role": "system", "content": SYSTEM_PROMPT}]
    messages += [{"role": m["role"], "content": m["content"][:1500]}
                 for m in history[-HISTORY_TURNS * 2:]]
    messages.append({"role": "user", "content": user})
    return messages, best


def stream_answer(messages: list[dict]):
    client = Groq(api_key=os.getenv("GROQ_API_KEY"))
    stream = client.chat.completions.create(
        model=GROQ_MODEL,
        messages=messages,
        temperature=0.2,
        max_completion_tokens=2000,
        stream=True,
        **({"reasoning_effort": "low"} if "gpt-oss" in GROQ_MODEL else {}),
    )
    for part in stream:
        if part.choices and part.choices[0].delta.content:
            yield part.choices[0].delta.content
