#!/usr/bin/env python3
"""
gr - RAG over "Generative recall on Semantic ID" documents
Sources: Transcript.rtf + Presentation prep for Feb27.pptx
Usage:
    python3 gr.py "your question here"
    python3 gr.py  (interactive mode)
"""

import sys
import re
import math
import json
import urllib.request
import urllib.error
import os
from collections import Counter
from pptx import Presentation

DOCS_DIR = "/Users/g0c07tk/Downloads/Generative recall on Semantic ID"
ANTHROPIC_API_KEY = os.environ.get("ANTHROPIC_API_KEY", "")

# ─────────────────────────────────────────────
# Document Parsing
# ─────────────────────────────────────────────

def parse_rtf(path):
    """Strip RTF markup and return plain text."""
    with open(path, "r", encoding="utf-8", errors="ignore") as f:
        raw = f.read()
    # Remove RTF header/groups
    text = re.sub(r"\\[a-z]+\*?-?[0-9]* ?", " ", raw)
    text = re.sub(r"[{}\\]", " ", text)
    text = re.sub(r"\'[0-9a-fA-F]{2}", " ", text)  # hex escapes
    text = re.sub(r"[ \t]+", " ", text)
    text = "\n".join(l.strip() for l in text.splitlines() if l.strip())
    return text


def parse_pptx(path):
    """Extract text from all slides, one chunk per slide."""
    prs = Presentation(path)
    slides = []
    for i, slide in enumerate(prs.slides, 1):
        parts = []
        for shape in slide.shapes:
            if hasattr(shape, "text") and shape.text.strip():
                parts.append(shape.text.strip())
        if parts:
            slides.append(f"[Slide {i}] " + " | ".join(parts))
    return "\n\n".join(slides)


# ─────────────────────────────────────────────
# Chunking
# ─────────────────────────────────────────────

def chunk_text(text, chunk_size=300, overlap=50):
    """Split text into overlapping word-chunks."""
    words = text.split()
    chunks = []
    step = chunk_size - overlap
    for i in range(0, max(1, len(words) - overlap), step):
        chunk = " ".join(words[i : i + chunk_size])
        if chunk.strip():
            chunks.append(chunk)
    return chunks


# ─────────────────────────────────────────────
# Pure-Python TF-IDF Retrieval
# ─────────────────────────────────────────────

def tokenize(text):
    return re.findall(r"\b[a-z][a-z0-9]{1,}\b", text.lower())


def build_index(chunks):
    """Build TF-IDF index from chunks."""
    N = len(chunks)
    tf_list = []
    df = Counter()
    for chunk in chunks:
        tokens = tokenize(chunk)
        tf = Counter(tokens)
        total = len(tokens) or 1
        tf_norm = {t: c / total for t, c in tf.items()}
        tf_list.append(tf_norm)
        for t in set(tokens):
            df[t] += 1
    idf = {t: math.log((N + 1) / (v + 1)) + 1 for t, v in df.items()}
    tfidf = []
    for tf in tf_list:
        vec = {t: w * idf.get(t, 1) for t, w in tf.items()}
        norm = math.sqrt(sum(v * v for v in vec.values())) or 1
        tfidf.append({t: v / norm for t, v in vec.items()})
    return tfidf, idf


def score_query(query, tfidf_index, idf):
    """Cosine similarity between query and each chunk."""
    tokens = tokenize(query)
    total = len(tokens) or 1
    qtf = Counter(tokens)
    qvec = {t: (c / total) * idf.get(t, 1) for t, c in qtf.items()}
    qnorm = math.sqrt(sum(v * v for v in qvec.values())) or 1
    qvec = {t: v / qnorm for t, v in qvec.items()}
    scores = []
    for doc_vec in tfidf_index:
        score = sum(qvec.get(t, 0) * doc_vec.get(t, 0) for t in qvec)
        scores.append(score)
    return scores


def retrieve(query, chunks, tfidf_index, idf, top_k=5):
    scores = score_query(query, tfidf_index, idf)
    ranked = sorted(enumerate(scores), key=lambda x: x[1], reverse=True)
    return [chunks[i] for i, s in ranked[:top_k] if s > 0]


# ─────────────────────────────────────────────
# Generation via Anthropic API
# ─────────────────────────────────────────────

def generate(question, context_chunks):
    context = "\n\n---\n\n".join(context_chunks)
    prompt = f"""You are answering questions about a Walmart internal meeting on "Generative Recall on Semantic Token/ID" — a recommendation system using semantic IDs and generative models.

Use ONLY the context below to answer. If the answer isn't in the context, say so.

CONTEXT:
{context}

QUESTION: {question}

ANSWER:"""

    if not ANTHROPIC_API_KEY:
        print("\n[No ANTHROPIC_API_KEY — returning retrieved context only]\n")
        print(context)
        return

    payload = json.dumps({
        "model": "claude-sonnet-4-5",
        "max_tokens": 1024,
        "messages": [{"role": "user", "content": prompt}]
    }).encode()

    req = urllib.request.Request(
        "https://api.anthropic.com/v1/messages",
        data=payload,
        headers={
            "x-api-key": ANTHROPIC_API_KEY,
            "anthropic-version": "2023-06-01",
            "content-type": "application/json",
        },
        method="POST"
    )
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            result = json.loads(resp.read())
            print("\n" + result["content"][0]["text"])
    except urllib.error.HTTPError as e:
        body = e.read().decode()
        print(f"\n[API error {e.code}]: {body}")
    except Exception as e:
        print(f"\n[Error]: {e}")
        print("\nRelevant context:\n" + context)


# ─────────────────────────────────────────────
# Main
# ─────────────────────────────────────────────

def build_corpus():
    rtf_text = parse_rtf(f"{DOCS_DIR}/Transcript.rtf")
    pptx_text = parse_pptx(f"{DOCS_DIR}/Presentation prep for Feb27.pptx")
    full_text = f"[TRANSCRIPT]\n{rtf_text}\n\n[SLIDES]\n{pptx_text}"
    chunks = chunk_text(full_text, chunk_size=250, overlap=40)
    tfidf_index, idf = build_index(chunks)
    return chunks, tfidf_index, idf


def ask(question, chunks, tfidf_index, idf):
    hits = retrieve(question, chunks, tfidf_index, idf, top_k=5)
    if not hits:
        print("No relevant context found.")
        return
    generate(question, hits)


def main():
    print("Building index...", end=" ", flush=True)
    chunks, tfidf_index, idf = build_corpus()
    print(f"done ({len(chunks)} chunks)\n")

    if len(sys.argv) > 1:
        question = " ".join(sys.argv[1:])
        print(f"Q: {question}")
        ask(question, chunks, tfidf_index, idf)
    else:
        print("gr — RAG on Generative Recall on Semantic ID")
        print("Type 'exit' to quit.\n")
        while True:
            try:
                question = input("Q: ").strip()
            except (EOFError, KeyboardInterrupt):
                print()
                break
            if not question or question.lower() in ("exit", "quit"):
                break
            ask(question, chunks, tfidf_index, idf)
            print()


if __name__ == "__main__":
    main()
