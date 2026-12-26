"""
RAG pipeline  --  answers Question 4 (prompt engineering) and
Question 5 (Q&A system implementation).

    question
      -> Retriever.search_filtered()      [retrieval]
      -> build_context()                  [context assembly]
      -> SYSTEM_PROMPT + USER_TEMPLATE    [prompt engineering]
      -> LLM.chat()                       [generation]
      -> _validate()                      [output guard]
      -> {answer, sources}                [grounded response]
"""

import re

import config
from llm import LLM
from retriever import Retriever


# ---------------------------------------------------------------------------
# Prompt engineering (Question 4)
# ---------------------------------------------------------------------------
# Design notes, written against a 0.5B parameter model:
#
#   * Small models degrade sharply as the number of simultaneous instructions
#     grows. An earlier six-rule version caused the model to latch onto a
#     single rule (emit a citation) and drop the rest, producing output that
#     was just "[filename]" with no answer. Three rules is the working limit.
#   * Source citation was removed from the model's job entirely. The CLI and
#     Streamlit UI already display sources from retrieval metadata, so making
#     the LLM restate them spent capability on redundant work.
#   * The refusal instruction is placed first, because instruction adherence
#     in small models decays with position in the prompt.
#   * Two contrasting worked examples are included. Few-shot demonstration is
#     far more reliable than description for models this size.
#   * Both examples share the SAME context and differ only in the question.
#     This is deliberate: the failure being corrected was the model answering
#     "what is the warranty period?" with the full-overhaul interval (24000 h
#     / 3 years) simply because a plausible duration was present. Teaching
#     refusal only on contexts where nothing relevant exists does not cover
#     that case. The model must learn that a number is usable only when its
#     LABEL matches the question, not merely when its TYPE looks right.
SYSTEM_PROMPT = """You are an industrial technical support assistant.

Rule 1: If the CONTEXT does not answer the question, reply with exactly this \
sentence and nothing else: That information is not present in the provided \
documents.
Rule 2: Only use a number from the CONTEXT if the label next to that number \
matches what the question asks about. A maintenance interval is not a \
warranty. An inspection interval is not a lubrication interval. If no label \
matches, use Rule 1.
Rule 3: Copy numbers, codes and units exactly as written. Never guess.

Example 1:
CONTEXT: | Task | Interval |
| Bearing lubrication - regrease | Every 2000 operating hours |
| Full overhaul | Every 24000 operating hours or 3 years |
QUESTION: What is the bearing lubrication interval?
ANSWER: Every 2000 operating hours.

Example 2:
CONTEXT: | Task | Interval |
| Bearing lubrication - regrease | Every 2000 operating hours |
| Full overhaul | Every 24000 operating hours or 3 years |
QUESTION: What is the warranty period?
ANSWER: That information is not present in the provided documents.

Example 2 is the important one. The CONTEXT contains time periods, but none \
of them is labelled as a warranty, so the answer is the Rule 1 sentence even \
though numbers are present."""


USER_TEMPLATE = """CONTEXT:
{context}

QUESTION:
{question}
ANSWER:"""


NO_CONTEXT_ANSWER = (
    "That information is not present in the provided documents."
)


# ---------------------------------------------------------------------------
def build_context(results):
    """Format retrieved chunks into a numbered, source-labelled block."""
    blocks = []
    for i, r in enumerate(results, start=1):
        blocks.append(f"[{i}] {r['text']}")
    return "\n\n---\n\n".join(blocks)


def _validate(answer):
    """
    Guard against degenerate small-model output.

    Returns the cleaned answer, or the refusal string if the model produced
    nothing usable (empty output, or only a bracketed filename / citation
    marker with no prose).
    """
    if not answer:
        return NO_CONTEXT_ANSWER

    # Strip any stray citation brackets the model emitted anyway.
    stripped = re.sub(r"\[[^\]]*\]", "", answer).strip()
    stripped = stripped.strip("*_-: \n")

    # Fewer than three characters of real content means it failed to answer.
    if len(stripped) < 3:
        return NO_CONTEXT_ANSWER

    return stripped


class RAGChatbot:
    def __init__(self):
        self.retriever = Retriever()
        self.llm = LLM.get()

    def ask(self, question, k=config.TOP_K):
        """
        Return:
            {
              "answer":  str,
              "sources": [ {source, chunk_id, score, text}, ... ],
              "grounded": bool
            }
        """
        question = (question or "").strip()
        if not question:
            return {"answer": "Please ask a question.",
                    "sources": [], "grounded": False}

        results = self.retriever.search_filtered(question, k=k)

        # Nothing above the relevance floor -> refuse before burning tokens.
        if not results:
            return {"answer": NO_CONTEXT_ANSWER,
                    "sources": [], "grounded": False}

        context = build_context(results)
        user_prompt = USER_TEMPLATE.format(context=context, question=question)

        raw = self.llm.chat(SYSTEM_PROMPT, user_prompt)
        answer = _validate(raw)

        grounded = answer != NO_CONTEXT_ANSWER
        return {
            "answer": answer,
            "sources": results if grounded else [],
            "grounded": grounded,
        }
