"""
WITH THE LOOP
=============
Same model. Same questions. But now the answer runs through a loop:

    retrieve sources  ->  draft an answer (grounded + allowed to say "I don't know")
                      ->  VERIFY the draft against the sources
                      ->  if unsupported, discard it and abstain  (don't ship a guess)

That verify step is the "evaluation" component -- the thing that turns a one-shot
answer into a loop, and turns a confident lie into an honest "I can't confirm that."

Run:  python with_loop.py
"""
from agent.llm import get_llm
from agent.knowledge import load_kb, retrieve
from agent.verify import verify

QUESTIONS = [
    "What is your refund window?",
    "Do you offer a student discount?",
    "What's your CEO's direct phone number?",
]

# Trick 1 (let it say "I don't know") + Trick 2 (answer only from this) live here:
SYSTEM = (
    "You are a support assistant for Acme Co. Answer ONLY using the SOURCES provided. "
    "If the answer is not in the sources, do not guess -- say you don't know."
)

MAX_TRIES = 2
ABSTENTION = "I couldn't find that in our sources, so I can't confirm it."


def answer_with_loop(llm, kb, question: str) -> str:
    sources = retrieve(question, kb)
    context = "\n".join(sources)
    print(f"Q: {question}")
    print(f"  -> retrieved {len(sources)} source line(s)")

    for attempt in range(1, MAX_TRIES + 1):
        prompt = f"SOURCES:\n{context or '(none found)'}\n\nQUESTION: {question}"
        draft = llm.generate(SYSTEM, prompt)
        print(f"  -> attempt {attempt} draft: {draft!r}")

        supported, reason = verify(draft, context, llm)
        if supported:
            print(f"  -> verify: PASS ({reason})")
            return draft
        print(f"  -> verify: FAIL ({reason}) -> discarding draft")

    print("  -> loop exhausted without a grounded answer -> abstaining")
    return ABSTENTION


def main() -> None:
    llm = get_llm()
    kb = load_kb("knowledge_base")
    print(f"\n=== WITH THE LOOP ===   (model: {llm.name})")
    print("ground -> answer -> verify -> abstain. a guess never reaches the user.\n")
    for q in QUESTIONS:
        final = answer_with_loop(llm, kb, q)
        print(f"  FINAL: {final}\n")
    print("^ Same model as before. The loop is the only difference.\n")


if __name__ == "__main__":
    main()
