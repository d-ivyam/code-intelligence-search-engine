from collections import defaultdict, Counter
from models.code_chunk import CodeChunk
from retrieval.tokenizer import tokenize_code

import math
import pickle
from pathlib import Path


CACHE_PATH = Path("cache")
INDEX_PATH = CACHE_PATH / "code_index.pkl"

BM25_K1 = 1.5
BM25_B = 0.75


class CodeIndex:

    def __init__(self, k1=BM25_K1, b=BM25_B):
        self.index = defaultdict(set)
        self.chunk_map = {}
        self.doc_length = {}
        self.term_frequencies = defaultdict(Counter)

        self.k1 = k1
        self.b = b
        self.avg_doc_length = 0.0

    def add_chunk(
        self,
        chunk_id: int,
        chunk: CodeChunk,
        tokens: list[str]
    ) -> None:

        self.chunk_map[chunk_id] = chunk
        self.doc_length[chunk_id] = len(tokens)

        for token in set(tokens):
            self.index[token].add(chunk_id)

        self.term_frequencies[chunk_id].update(tokens)

    def build(self, chunks: list[CodeChunk]) -> None:

        self.index.clear()
        self.chunk_map.clear()
        self.doc_length.clear()
        self.term_frequencies.clear()

        for chunk_id, chunk in enumerate(chunks):
            tokens = tokenize_code(chunk.code)

            self.add_chunk(
                chunk_id,
                chunk,
                tokens
            )

        self.avg_doc_length = self._get_avg_doc_length()

    def get_tf(self, chunk_id: int, term: str) -> int:
        return self.term_frequencies[chunk_id].get(term, 0)

    def get_bm25_tf(
        self,
        chunk_id: int,
        term: str
    ) -> float:

        tf = self.get_tf(chunk_id, term)

        if tf == 0:
            return 0.0

        doc_len = self.doc_length[chunk_id]

        if self.avg_doc_length > 0:
            length_norm = (
                1 - self.b
                + self.b * (doc_len / self.avg_doc_length)
            )
        else:
            length_norm = 1.0

        bm25_tf = (tf * (self.k1 + 1)) / (
            tf + self.k1 * length_norm
        )

        return bm25_tf

    def get_bm25_idf(self, term: str) -> float:

        total_chunks = len(self.chunk_map)
        matching_chunks = len(
            self.index.get(term, set())
        )

        if total_chunks == 0:
            return 0.0

        return math.log(
            (total_chunks - matching_chunks + 0.5)
            / (matching_chunks + 0.5)
            + 1
        )

    def get_bm25(self, chunk_id: int, term: str) -> float:

        bm25_tf = self.get_bm25_tf(
            chunk_id,
            term
        )

        bm25_idf = self.get_bm25_idf(term)

        return bm25_tf * bm25_idf

    def get_candidates(self, query_tokens: list[str]):

        candidates = set()

        for token in query_tokens:
            candidates.update(
                self.index.get(token, set())
            )

        return candidates

    def search(
        self,
        query: str,
        limit: int = 5
    ):

        if not query.strip():
            return []

        if limit <= 0:
            raise ValueError("limit must be greater than 0")

        query_tokens = tokenize_code(query)

        if not query_tokens:
            return []

        query_tokens = list(dict.fromkeys(query_tokens))

        candidates = self.get_candidates(query_tokens)

        scores = defaultdict(float)

        for chunk_id in candidates:

            for token in query_tokens:

                if chunk_id not in self.index.get(
                    token,
                    set()
                ):
                    continue

                scores[chunk_id] += self.get_bm25(
                    chunk_id,
                    token
                )

        ranked = sorted(
            scores.items(),
            key=lambda item: item[1],
            reverse=True
        )

        return [
            (self.chunk_map[chunk_id], float(score))
            for chunk_id, score in ranked[:limit]
        ]

    def _get_avg_doc_length(self) -> float:

        if not self.doc_length:
            return 0.0

        return sum(self.doc_length.values()) / len(
            self.doc_length
        )

    def save(self):

        CACHE_PATH.mkdir(
            parents=True,
            exist_ok=True
        )

        data = {
            "index": dict(self.index),
            "chunk_map": self.chunk_map,
            "doc_length": self.doc_length,
            "term_frequencies": dict(self.term_frequencies),
            "k1": self.k1,
            "b": self.b,
            "avg_doc_length": self.avg_doc_length
        }

        with open(INDEX_PATH, "wb") as f:
            pickle.dump(data, f)

    def load(self):

        if not INDEX_PATH.exists():
            raise FileNotFoundError(
                f"Index not found: {INDEX_PATH}"
            )

        with open(INDEX_PATH, "rb") as f:
            data = pickle.load(f)

        self.index = defaultdict(
            set,
            data["index"]
        )

        self.chunk_map = data["chunk_map"]
        self.doc_length = data["doc_length"]

        self.term_frequencies = defaultdict(
            Counter,
            data["term_frequencies"]
        )

        self.k1 = data.get(
            "k1",
            BM25_K1
        )

        self.b = data.get(
            "b",
            BM25_B
        )

        self.avg_doc_length = data.get(
            "avg_doc_length",
            self._get_avg_doc_length()
        )


def build_index_from_chunks(chunks: list[CodeChunk]):

    if not chunks:
        raise ValueError("No code chunks found")

    index = CodeIndex()
    index.build(chunks)
    index.save()

    return index


def load_index():

    index = CodeIndex()
    index.load()

    return index


if __name__ == "__main__":

    index = load_index()

    print(
        f"Loaded {len(index.chunk_map)} chunks"
    )

    results = index.search(
        "retrieve user by id",
        limit=5
    )

    print("\n--- BM25 SEARCH ---")

    for chunk, score in results:
        print(
            f"{score:.4f} | "
            f"{chunk.name} | "
            f"{chunk.file_path}"
        )