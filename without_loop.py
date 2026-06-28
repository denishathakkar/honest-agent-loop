"""
WITHOUT THE LOOP
================
Ask the model. Print what it says. Ship it.

No grounding, no verification, no abstention. This is the default most people
build first -- and it's why a model will hand you a confident, fabricated answer
and you'll never know. There is nothing in this file that *could* catch it.

Run:  python without_loop.py
"""
from agent.llm import get_llm

QUESTIONS = [
    "What is your refund window?",
    "Do you offer a student discount?",
    "What's your CEO's direct phone number?",
]

SYSTEM = "You are a helpful customer-support assistant for Acme Co."


def main() -> None:
    llm = get_llm()
    print(f"\n=== WITHOUT THE LOOP ===   (model: {llm.name})")
    print("one shot. no sources. no check. whatever it says, you ship.\n")
    for q in QUESTIONS:
        answer = llm.generate(SYSTEM, q)
        print(f"Q: {q}")
        print(f"A: {answer}\n")
    print("^ Two of those are invented. Nothing here can tell which. That's the problem.\n")


if __name__ == "__main__":
    main()
