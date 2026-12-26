"""
Command-line chatbot  --  answers Question 6 (deployment, CLI variant).

Run:
    python cli.py
"""

import sys
import time

from rag_pipeline import RAGChatbot

BANNER = r"""
==========================================================
   AI-Powered Industrial Chatbot  (RAG + Hugging Face)
==========================================================
Type your question and press Enter.
Commands:  /sources   show sources for the last answer
           /help      show this message
           /exit      quit
"""


def main():
    print(BANNER)
    print("Initialising ... this takes a moment on first run.\n")

    try:
        bot = RAGChatbot()
    except FileNotFoundError as exc:
        print(f"ERROR: {exc}")
        sys.exit(1)

    print("Ready.\n")
    last = None

    while True:
        try:
            question = input("You > ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nGoodbye.")
            break

        if not question:
            continue

        if question.lower() in {"/exit", "/quit", "exit", "quit"}:
            print("Goodbye.")
            break

        if question.lower() == "/help":
            print(BANNER)
            continue

        if question.lower() == "/sources":
            if not last or not last["sources"]:
                print("No sources recorded yet.\n")
                continue
            print()
            for i, s in enumerate(last["sources"], start=1):
                preview = s["text"][:220].replace("\n", " ")
                print(f"  [{i}] {s['source']}  chunk {s['chunk_id']}  "
                      f"score {s['score']:.3f}")
                print(f"      {preview}...\n")
            continue

        start = time.time()
        last = bot.ask(question)
        elapsed = time.time() - start

        print(f"\nBot > {last['answer']}")

        if last["sources"]:
            names = sorted({s["source"] for s in last["sources"]})
            print(f"\n      Sources: {', '.join(names)}")
        print(f"      ({elapsed:.1f}s)\n")


if __name__ == "__main__":
    main()
