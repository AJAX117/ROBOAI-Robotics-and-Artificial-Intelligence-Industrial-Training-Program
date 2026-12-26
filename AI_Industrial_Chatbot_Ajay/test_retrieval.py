"""
Retrieval-only test  --  validates the index without loading the LLM.

Runs a set of probe questions through the retriever and prints what comes
back, so you can confirm the right chunks are being found before spending
time on generation.

Run:
    python test_retrieval.py
"""

from retriever import Retriever

# (question, a string that MUST appear in the retrieved text for a pass)
PROBES = [
    ("What is the bearing lubrication interval for the CP-200 pump?",
     "2000 operating hours"),
    ("What torque is specified for the casing cover bolts?",
     "285 Nm"),
    ("What does alarm code E-204 mean?",
     "Seal flush flow low"),
    ("How long must I wait for VFD capacitors to discharge?",
     "5 minutes"),
    ("What is the maximum idler skew when tracking the belt?",
     "2 degrees"),
    ("What PPE is needed for racking a breaker?",
     "Category 3"),
    ("What is the cure temperature for a belt splice?",
     "145"),
    ("Who is the plant manager?",
     None),                      # out of scope: expect a weak/empty result
]


def main():
    print("Loading retriever (embedding model only, no LLM)...\n")
    r = Retriever()

    passed = 0
    checked = 0

    for question, expected in PROBES:
        results = r.search_filtered(question)
        print("=" * 74)
        print(f"Q: {question}")

        if not results:
            print("   -> no chunks above MIN_SCORE (treated as out of scope)")
            if expected is None:
                print("   PASS (correctly rejected)")
                passed += 1
            else:
                print(f"   FAIL (expected to find: {expected})")
            checked += 1
            print()
            continue

        for i, res in enumerate(results, start=1):
            preview = " ".join(res["text"].split())[:110]
            print(f"   [{i}] {res['score']:.3f}  {res['source']:32s} {preview}...")

        if expected is not None:
            joined = " ".join(res["text"] for res in results)
            hit = expected.lower() in joined.lower()
            print(f"   {'PASS' if hit else 'FAIL'} - looking for: {expected}")
            passed += int(hit)
            checked += 1
        else:
            top = results[0]["score"]
            print(f"   top score {top:.3f} - out-of-scope probe, "
                  f"{'weak as expected' if top < 0.40 else 'SUSPICIOUSLY HIGH'}")
            passed += int(top < 0.40)
            checked += 1

        print()

    print("=" * 74)
    print(f"Retrieval probes passed: {passed}/{checked}")
    if passed < checked:
        print("\nIf a probe failed, try raising TOP_K in config.py to 6 and "
              "re-running this script. No re-ingest needed.")


if __name__ == "__main__":
    main()
