"""
Dense retriever  --  the "R" in RAG.

Loads the FAISS index built by ingest.py and returns the most semantically
similar document chunks for a natural-language query.
"""

import pickle

import faiss

from sentence_transformers import SentenceTransformer

import config


class Retriever:
    def __init__(self):
        if not config.INDEX_PATH.exists() or not config.CHUNKS_PATH.exists():
            raise FileNotFoundError(
                "No index found. Run `python ingest.py` first."
            )

        self.index = faiss.read_index(str(config.INDEX_PATH))
        with open(config.CHUNKS_PATH, "rb") as fh:
            self.chunks = pickle.load(fh)

        self.encoder = SentenceTransformer(config.EMBEDDING_MODEL)

    def search(self, query, k=config.TOP_K):
        """
        Return a list of dicts:
            {"text": ..., "source": ..., "chunk_id": ..., "score": float}
        sorted by descending cosine similarity.
        """
        query_vec = self.encoder.encode(
            [query],
            convert_to_numpy=True,
            normalize_embeddings=True,
        ).astype("float32")

        scores, indices = self.index.search(query_vec, k)

        results = []
        for score, idx in zip(scores[0], indices[0]):
            if idx < 0:
                continue
            record = dict(self.chunks[idx])
            record["score"] = float(score)
            results.append(record)

        return results

    def search_filtered(self, query, k=config.TOP_K,
                        min_score=config.MIN_SCORE):
        """Same as search() but drops chunks below the relevance floor."""
        return [r for r in self.search(query, k) if r["score"] >= min_score]
