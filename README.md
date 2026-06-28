# honest-agent-loop

Two tiny agents answering the same questions from the same docs. One ships whatever
the model says. The other runs a **loop** — ground → answer → verify → abstain — so a
guess never reaches the user.

The verify step is a **generic, model-agnostic guard** (`groundcheck.py`): hand it any
answer + the context the model was given, and if the answer isn't grounded in that
context — or there was no context and it answered anyway — it catches it. Any domain,
any model, any framework.

## Run it (no API key, no installs)

```bash
python without_loop.py     # one shot, no checks — confidently makes things up
python with_loop.py        # the loop — grounds, verifies, and abstains instead
python example_generic.py  # proof the guard works on a totally unrelated domain
```

Everything runs on a built-in offline simulation of a model. The simulated model does
the one thing every model does: it **generates a confident answer to everything**,
whether it knows or not. The difference between the scripts is never the model — it's
the system around it.

## The two skills

1. **`grounded-answers`** — the prompting half. Make the model answer *only* from the
   context, and make "I don't know" an allowed answer. Lowers the error rate.
2. **`catch-hallucinations`** — the verification half. After the model answers, check
   every claim against the context and **catch** anything ungrounded. Contains the rest.

Both live in `skills/` as drop-in Claude Agent Skills. You need both: grounding gets the
right material in front of the model; verification makes sure it stayed on it.

## The generic guard (use it on any agent)

`groundcheck.py` is standalone and dependency-free. Drop it after *any* model call:

```python
from groundcheck import guard

draft = your_model(question, context)   # any model, any framework
final = guard(draft, context)           # ships the draft, or abstains if ungrounded
```

Or gate any pipeline from the shell (exits non-zero when ungrounded):

```bash
python groundcheck.py --answer @answer.txt --context @sources.txt
```

What it catches, for any request:

- a made-up **number / date / percentage** that isn't in the context
- a **quoted span** that isn't in the context
- an **off-source** answer that overlaps the context nowhere
- an answer given with **no context at all**

An honest abstention always passes.

## Run against a real model (optional)

```bash
pip install -r requirements.txt
export ANTHROPIC_API_KEY=sk-ant-...
export ANTHROPIC_MODEL=claude-sonnet-4-6   # or your preferred current model id
python with_loop.py
```

With a key set, drafting uses the Anthropic API and `groundcheck` uses an LLM-as-judge
faithfulness check instead of the offline heuristic.

## The idea in one diagram

```
WITHOUT          ask ──> model ──> answer ──> ship  (hope it's true)

WITH      ask ──> retrieve ──> model ──> verify ──> grounded? ──> ship
                                  ▲                     │ no
                                  └──── abstain / retry ◀┘
```

## What maps to what

| Concept                               | Where it lives                                |
| ------------------------------------- | --------------------------------------------- |
| Skill 1 — answer only from context    | system prompt in `with_loop.py` + `skills/grounded-answers` |
| Skill 2 — verify & catch (any domain) | `groundcheck.py` + `skills/catch-hallucinations` |
| The loop / evaluation step            | `groundcheck` + the retry loop in `with_loop.py` |
| Factuality vs faithfulness            | grounding catches one, the guard the other    |

## Honest limits (on purpose)

- This **reduces** hallucination; it does not eliminate it. Grounding lowers the rate,
  the guard contains the rest. Anyone promising zero is selling something.
- The offline retriever and guard are deliberately tiny. Real systems use embeddings, a
  vector store, and an LLM-as-judge — the *shape* is identical.
- Telling a model to abstain helps but isn't reliable alone. That's exactly why the
  guard exists: don't trust, verify.

## Files

```
without_loop.py                  the naive agent
with_loop.py                     the looped agent
example_generic.py               the guard on an unrelated domain (no model needed)
groundcheck.py                   the generic, model-agnostic guard (importable + CLI)
agent/llm.py                     real Anthropic backend + offline simulation
agent/knowledge.py               tiny keyword retriever over knowledge_base/
agent/verify.py                  thin wrapper over groundcheck for the demo loop
knowledge_base/company_faq.md    the only source the demo agent may answer from
skills/grounded-answers/         skill 1 — answer only from context
skills/catch-hallucinations/     skill 2 — verify & catch, any domain
```
