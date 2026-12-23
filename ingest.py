"""Build the search index from every PDF in data/.  Run: python ingest.py"""
import json
import re

import faiss
from pypdf import PdfReader
from sentence_transformers import SentenceTransformer

from config import CHUNK_OVERLAP, CHUNK_SIZE, DATA_DIR, EMBED_MODEL, INDEX_DIR

HEADER = re.compile(r"EXCEL COMPLETE HANDBOOK · ENHANCED EDITION(\s*Page\s*\d+)?")
# Contents table only; the chapter that follows on the same page is kept.
CONTENTS = re.compile(r"\nContents\n.*?(?=\n1\. Excel fundamentals)", re.S)

# Formulas that are printed wrongly in the PDF.
FIXES = {
    '=AND($D2"Done")': '=AND($D2<TODAY(),$E2<>"Done")',
    '">="&F1;': '">="&F1',
    '"<="&G1;': '"<="&G1',
}


def clean(text: str) -> str:
    text = HEADER.sub("", text).replace("\x7f", "-")
    text = CONTENTS.sub("\n", text)
    for wrong, right in FIXES.items():
        text = text.replace(wrong, right)
    return text.strip()


def load_text() -> str:
    pages = []
    for pdf in sorted(DATA_DIR.glob("*.pdf")):
        for number, page in enumerate(PdfReader(pdf).pages, start=1):
            text = page.extract_text() or ""
            if number == 1 and "LEARN PRACTISE APPLY" in text:  # cover
                continue
            pages.append(clean(text))
    return "\n".join(pages)


def split(text: str) -> list[str]:
    """Line-aware chunks, so formulas and table rows are not cut in half."""
    chunks, current = [], []
    for line in text.splitlines():
        if current and len("\n".join(current + [line])) > CHUNK_SIZE:
            chunks.append("\n".join(current))
            overlap = []
            for old in reversed(current):
                if len("\n".join([old] + overlap)) > CHUNK_OVERLAP:
                    break
                overlap.insert(0, old)
            current = overlap
        current.append(line)
    if current:
        chunks.append("\n".join(current))
    return chunks


def build() -> None:
    chunks = split(load_text())
    if not chunks:
        raise SystemExit("No text found. Put a PDF in the data/ folder.")
    model = SentenceTransformer(EMBED_MODEL)
    vectors = model.encode(chunks, normalize_embeddings=True).astype("float32")
    index = faiss.IndexFlatIP(vectors.shape[1])
    index.add(vectors)
    INDEX_DIR.mkdir(exist_ok=True)
    faiss.write_index(index, str(INDEX_DIR / "index.faiss"))
    (INDEX_DIR / "chunks.json").write_text(json.dumps(chunks), encoding="utf-8")
    print(f"Indexed {len(chunks)} chunks")


if __name__ == "__main__":
    build()
