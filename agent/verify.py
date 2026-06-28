"""
The verify step used by the demo loop is just a thin wrapper around the generic,
domain-agnostic `groundcheck` module at the repo root. Same check, any domain.
"""
from __future__ import annotations
from groundcheck import check


def verify(answer: str, context: str, llm) -> tuple[bool, str]:
    judge = llm if hasattr(llm, "judge") else None
    r = check(answer, context, judge)
    return r.grounded, r.reason
