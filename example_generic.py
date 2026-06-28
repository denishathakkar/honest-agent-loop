"""
Proof that the guard is generic: no company, no FAQ, no model required.
Just (answer, context) pairs from a totally unrelated domain.

Run:  python example_generic.py
"""
from groundcheck import check, guard

# The context could be ANYTHING: a doc, a retrieved passage, an API result.
CONTEXT = "The Eiffel Tower is located in Paris and was completed in 1889."

CASES = {
    "grounded":            "The Eiffel Tower is in Paris, finished in 1889.",
    "made-up number":      "The Eiffel Tower is in Paris and stands 450 meters tall.",
    "answered off-source": "Mount Everest is the tallest mountain on Earth.",
    "honest abstention":   "I couldn't find that in the context.",
}

print("\nCONTEXT:", CONTEXT, "\n")
for label, answer in CASES.items():
    r = check(answer, CONTEXT)
    mark = "OK " if r.grounded else "CATCH"
    print(f"[{mark}] {label}")
    print(f"        answer : {answer}")
    print(f"        verdict: {'grounded' if r.grounded else 'NOT grounded'} — {r.reason}")
    print(f"        shipped: {guard(answer, CONTEXT)}\n")
