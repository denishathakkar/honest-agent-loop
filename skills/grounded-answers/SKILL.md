---
name: grounded-answers
description: Use when an AI agent answers questions and should rely only on provided context (retrieved passages, a doc, an API result, pasted source) instead of its own memory. Enforces "answer only from the sources" plus explicit permission to say "I don't know" when the sources don't cover the question. Trigger for RAG assistants, support bots, doc Q&A, or any agent where a confident wrong answer is worse than no answer.
---

# Grounded Answers

The prompting half of stopping hallucinations: make the model answer **only** from the
context it was given, and make abstention an allowed, first-class outcome.

## When to use

Any task where the agent has a trusted source in hand — retrieved chunks, a document,
a database row, an API response — and must not answer from its own training memory.

## How to do it

1. **Put the source in the prompt, clearly separated** from the question (e.g. a
   `SOURCES:` block above the `QUESTION:`).
2. **Constrain the model to the source.** State plainly: answer only from the sources;
   do not use outside knowledge.
3. **Make "I don't know" allowed.** Tell the model that if the answer isn't in the
   sources, saying so is the correct response, not a failure. Models default to
   guessing because training rewards a confident guess over an abstention — you have
   to explicitly undo that.

A system prompt that does all three:

> Answer ONLY using the SOURCES provided. Do not use outside knowledge. If the answer
> is not in the sources, do not guess — say you don't know.

## Important limit

This **reduces** hallucination; it does not eliminate it. A model told to stay on
source will still sometimes stray. Grounded answering is necessary but not sufficient —
pair it with the `catch-hallucinations` skill, which verifies the answer afterward
instead of trusting the instruction.
