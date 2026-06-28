---
name: catch-hallucinations
description: Use to verify that an AI answer is actually supported by the context it was given, for ANY request in ANY domain. Given a model's answer plus the context (retrieved passages, a doc, an API result), it flags claims that don't appear in the context — or catches that the model answered with no grounding at all — and abstains instead of shipping a guess. Trigger to add a safety check after any model call, gate a RAG/agent pipeline, or wrap an existing assistant without changing its prompts.
---

# Catch Hallucinations

The verification half: a generic, model-agnostic guard you run **after** any model
call. It doesn't care about the domain, the model, or the prompt. It asks one
question — *is this answer actually supported by the context we gave it?* — and if
not, it catches it.

This is the step most builds skip. Telling a model to stay grounded (see the
`grounded-answers` skill) lowers the error rate but does not zero it, so you verify
rather than trust.

## When to use

After **any** request where the agent had context in hand: RAG answers, doc Q&A, tool
results summarized by a model, an existing assistant you can't or don't want to
re-prompt. Wrap its output and gate on the result.

## How it works

For a given `(answer, context)`:

1. **Abstention is safe.** If the answer already says "I don't know / not in the
   context," pass it through.
2. **Check the concrete claims.** Every number, percentage, date, and quoted span in
   the answer must appear in the context. Any that don't are flagged.
3. **Check for off-source answers.** If *nothing* in the answer overlaps the context —
   or there was no context at all and it answered anyway — it came from somewhere
   other than the source. Catch it.
4. **Catch = don't ship the guess.** Discard the draft and return an honest abstention
   (or retry once with stricter grounding, then abstain).

Prefer an **LLM-as-judge** faithfulness check when you can afford a second call
("reply SUPPORTED or UNSUPPORTED for whether every claim is in the context"); a
claim/overlap heuristic is a dependency-free fallback.

## Drop-in usage

In this repo the guard is `groundcheck.py`. It works on any domain:

```python
from groundcheck import guard

draft = your_model(question, context)      # whatever model / framework you use
final = guard(draft, context)              # ships the draft, or abstains if ungrounded
```

Or gate a pipeline from the shell (exits non-zero when ungrounded):

```bash
python groundcheck.py --answer @answer.txt --context @sources.txt
```

## Important limit

A guard contains hallucination; it doesn't abolish it. A heuristic can miss a
paraphrased fabrication, and even an LLM judge isn't perfect — hallucination detection
is still an open problem. Treat this as a strong safety net, not a guarantee, and say
so honestly.
