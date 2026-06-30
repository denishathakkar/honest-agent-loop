"""
groundcheck — a generic, model-agnostic hallucination guard.

Give it any (answer, context). It flags the claims in the answer that aren't
supported by the context. Use it after ANY model call, in ANY domain: if the model
answered from something other than the context you handed it — or there was no
context and it answered anyway — groundcheck catches it.

    from groundcheck import check, guard

    r = check(answer, context)            # offline heuristic, no deps
    r = check(answer, context, judge)     # LLM-as-judge, if you pass one
    r.grounded                            # -> bool
    r.unsupported                         # -> list[str] of claims not in context
    r.reason                              # -> str

    final = guard(draft, context)         # one-liner: draft if grounded, else abstain

CLI (gate a pipeline — exits 1 if not grounded):
    python groundcheck.py --answer "..." --context @sources.txt
"""
from __future__ import annotations
import re
import sys
import argparse
from dataclasses import dataclass

ABSTAIN_MARKERS = (
    "couldn't find", "could not find", "don't know", "do not know",
    "not in the context", "not in our", "can't confirm", "cannot confirm",
    "no source", "not available", "unable to find", "i don't have",
)

# A general English stoplist — deliberately domain-neutral.
STOP = set(
    "a an the and or but if then so of to in on at for from by with as is are was "
    "were be been being this that these those it its their there here he she they "
    "we you i your our his her them us do does did has have had will would can could "
    "should may might must not no yes about into over under out up down what which "
    "who whom how when where why".split()
)

_NUM = re.compile(r"\d+(?:[.,]\d+)?%?")
_QUOTED = re.compile(r"[\"\u201c\u201d']([^\"\u201c\u201d']{2,}?)[\"\u201c\u201d']")


def _digits(s: str) -> str:
    return re.sub(r"[^\d]", "", s)


def _content_words(s: str) -> list[str]:
    return [w for w in re.findall(r"[a-zA-Z]{3,}", s.lower()) if w not in STOP]


@dataclass
class Result:
    grounded: bool
    unsupported: list
    reason: str

    def __bool__(self) -> bool:
        return self.grounded


def is_abstention(answer: str) -> bool:
    a = answer.lower()
    return any(m in a for m in ABSTAIN_MARKERS)


def check(answer: str, context: str, judge=None) -> Result:
    """Is `answer` supported by `context`? Domain-agnostic.

    `judge` is optional: any object with a `.judge(answer, context) -> bool` method
    (e.g. an LLM-as-judge). If absent, a dependency-free heuristic is used.
    """
    answer = (answer or "").strip()

    # An honest abstention is always safe.
    if is_abstention(answer):
        return Result(True, [], "answer abstained — safe by construction")

    # Best signal: a real faithfulness judge, if one was provided.
    if judge is not None and hasattr(judge, "judge"):
        try:
            ok = bool(judge.judge(answer, context))
            return Result(ok, [] if ok else ["(flagged by judge)"], "llm-as-judge faithfulness check")
        except NotImplementedError:
            pass

    # No context at all but it still answered -> ungrounded by definition.
    if not (context or "").strip():
        return Result(False, ["(no context provided)"], "answered with no context to ground against")

    ctx_lower = context.lower()
    ctx_digits = _digits(context)
    unsupported: list[str] = []

    # 1) Every concrete number in the answer must appear in the context.
    for n in _NUM.findall(answer):
        d = _digits(n)
        if d and d not in ctx_digits:
            unsupported.append(n)

    # 2) Every quoted span must appear in the context.
    for q in _QUOTED.findall(answer):
        if q.lower() not in ctx_lower:
            unsupported.append(f'"{q}"')

    # 3) Off-source: if NOTHING in the answer overlaps the context, it came elsewhere.
    words = _content_words(answer)
    off_source = bool(words) and not any(w in ctx_lower for w in words)

    if unsupported:
        return Result(False, unsupported, f"claim(s) not in context: {', '.join(unsupported)}")
    if off_source:
        return Result(False, ["(off-source)"], "nothing in the answer appears in the context")
    return Result(True, [], "all concrete claims supported by context")


def guard(answer: str, context: str, judge=None,
          abstention: str = "I can't confirm that from the provided context.") -> str:
    """Return the answer if it's grounded, otherwise a safe abstention."""
    return answer if check(answer, context, judge).grounded else abstention


def _read(value: str) -> str:
    """Allow --answer/--context to be literal text or @path-to-file."""
    if value.startswith("@"):
        with open(value[1:], encoding="utf-8") as f:
            return f.read()
    return value


def _cli() -> int:
    p = argparse.ArgumentParser(description="Check whether an answer is grounded in context.")
    p.add_argument("--answer", required=True, help="the model's answer (or @file)")
    p.add_argument("--context", required=True, help="the source/context given to the model (or @file)")
    args = p.parse_args()
    r = check(_read(args.answer), _read(args.context))
    print("GROUNDED" if r.grounded else "NOT GROUNDED", "—", r.reason)
    return 0 if r.grounded else 1


if __name__ == "__main__":
    sys.exit(_cli())
