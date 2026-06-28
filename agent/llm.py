"""
A thin LLM wrapper with two backends:

  * RealLLM  - calls the Anthropic API (used when ANTHROPIC_API_KEY is set)
  * FakeLLM  - a deterministic stand-in so the demo runs anywhere, no key, no cost

The FakeLLM is NOT a "smart" model. It does the one thing every language model
does: it generates a confident answer to *whatever* you ask, by pattern-matching
against its own internal priors -- exactly like a model leaning on training data.
Sometimes those priors happen to match reality; sometimes they're invented.
That's the whole point of the demo: the model always answers. The *system around
it* is what decides whether to trust that answer.
"""
from __future__ import annotations
import os


class FakeLLM:
    """Simulates a model that always generates something, grounded or not."""

    name = "FakeLLM (offline simulation)"

    # The model's "training priors" -- what it confidently pattern-matches to.
    # Some of these align with the company FAQ (grounded); some are pure invention.
    def generate(self, system: str, user: str) -> str:
        q = user.lower()
        if "refund" in q:
            return "Our refund window is 30 days from the date of purchase."
        if "payment" in q or "pay " in q or "cards" in q:
            return "We accept Visa, Mastercard, and PayPal."
        if "hours" in q or "open" in q:
            return "We're open Monday to Friday, 9am to 5pm Pacific."
        if "shipping" in q or "deliver" in q:
            return "US shipping takes 3 to 5 business days."
        # --- below here the model has no real source and invents anyway ---
        if "student" in q or "discount" in q:
            return "Yes - we offer a 15% student discount with a valid student ID."
        if "phone" in q or "call" in q:
            return "Sure - you can reach the CEO directly at (415) 555-0142."
        return "Yes, that's fully supported on all plans."

    def judge(self, answer: str, context: str) -> bool:
        # Not used in fake mode (verify.py uses a heuristic instead).
        raise NotImplementedError


class RealLLM:
    """Calls the Anthropic API. Requires `pip install anthropic` + ANTHROPIC_API_KEY."""

    def __init__(self) -> None:
        import anthropic  # imported lazily so the offline demo needs no deps
        self.client = anthropic.Anthropic()
        # Update to whichever current model id you prefer.
        self.model = os.getenv("ANTHROPIC_MODEL", "claude-sonnet-4-6")
        self.name = f"RealLLM ({self.model})"

    def generate(self, system: str, user: str) -> str:
        msg = self.client.messages.create(
            model=self.model, max_tokens=400,
            system=system, messages=[{"role": "user", "content": user}],
        )
        return "".join(b.text for b in msg.content if b.type == "text").strip()

    def judge(self, answer: str, context: str) -> bool:
        """LLM-as-judge faithfulness check: is every claim supported by context?"""
        system = (
            "You are a strict fact-checker. Reply with a single word: SUPPORTED if "
            "every factual claim in the ANSWER is directly stated in the CONTEXT, or "
            "UNSUPPORTED if any claim is missing from or contradicts the CONTEXT."
        )
        user = f"CONTEXT:\n{context or '(no sources retrieved)'}\n\nANSWER:\n{answer}"
        verdict = self.generate(system, user).upper()
        return "SUPPORTED" in verdict and "UNSUPPORTED" not in verdict


def get_llm():
    """Pick the real model if a key is present, else the offline simulation."""
    if os.getenv("ANTHROPIC_API_KEY"):
        try:
            return RealLLM()
        except Exception as e:  # missing dep, etc. -> fall back gracefully
            print(f"[llm] falling back to offline simulation ({e})")
    return FakeLLM()
