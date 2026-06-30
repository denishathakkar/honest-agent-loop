"""
A deliberately tiny retriever. Real systems use embeddings + a vector store;
the lesson here is identical and doesn't need the machinery: pull the lines from
YOUR trusted source that overlap with the question, and hand only those to the model.
"""
from __future__ import annotations
import os
import re
import glob

_STOP = {"the", "a", "an", "is", "are", "do", "you", "your", "what", "of", "to",
         "for", "in", "on", "we", "i", "me", "my", "and", "or", "how", "can",
         "does", "offer", "have", "with"}


def _norm(token: str) -> str:
    token = re.sub(r"[^a-z0-9]", "", token.lower())
    return token[:-1] if token.endswith("s") and len(token) > 3 else token  # crude de-plural


def _tokens(text: str) -> set[str]:
    return {t for w in text.split() if (t := _norm(w)) and t not in _STOP}


def load_kb(kb_dir: str) -> list[str]:
    lines: list[str] = []
    for path in sorted(glob.glob(os.path.join(kb_dir, "*.md"))):
        with open(path, encoding="utf-8") as fh:
            for raw in fh:
                line = raw.strip().lstrip("-* ").strip()
                if line and not line.startswith("#"):
                    lines.append(line)
    return lines


def retrieve(question: str, kb_lines: list[str], k: int = 3, min_overlap: int = 1) -> list[str]:
    """Return up to k source lines that share at least `min_overlap` content words."""
    q = _tokens(question)
    scored = []
    for line in kb_lines:
        overlap = len(q & _tokens(line))
        if overlap >= min_overlap:
            scored.append((overlap, line))
    scored.sort(key=lambda s: s[0], reverse=True)
    return [line for _, line in scored[:k]]
