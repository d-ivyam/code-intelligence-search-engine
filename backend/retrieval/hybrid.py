from retrieval.semantic import load_semantic_index
from retrieval.bm25 import load_index
from models.code_chunk import CodeChunk


class HybridSearch:

    def __init__(self):

        self.bm25 = load_index()
        self.semantic = load_semantic_index()

    def search(
        self,
        query: str,
        limit: int = 5,
        rrf_k: int = 60
    ) -> list[tuple[CodeChunk, float]]:

        if not query.strip():
            raise ValueError("Query should not be empty")

        if limit <= 0:
            raise ValueError(
                "Limit must be greater than 0"
            )

        bm25_results = self.bm25.search(
            query,
            limit
        )

        semantic_results = self.semantic.search(
            query,
            limit
        )

        combined = self._combine_ranks(
            bm25_results,
            semantic_results,
            rrf_k
        )

        return [
            (result["chunk"], result["rrf_score"])
            for result in combined[:limit]
        ]

    def _combine_ranks(
        self,
        bm25_results,
        semantic_results,
        k = 60
    ):

        combined = {}

        for rank, (chunk, _) in enumerate(
            bm25_results,
            start=1
        ):

            chunk_id = self._get_chunk_id(chunk)

            combined[chunk_id] = {
                "chunk": chunk,
                "bm25_rank": rank,
                "semantic_rank": None
            }

        for rank, (chunk, _) in enumerate(
            semantic_results,
            start=1
        ):

            chunk_id = self._get_chunk_id(chunk)

            if chunk_id not in combined:

                combined[chunk_id] = {
                    "chunk": chunk,
                    "bm25_rank": None,
                    "semantic_rank": None
                }

            combined[chunk_id]["semantic_rank"] = rank

        for result in combined.values():

            score = 0.0

            if result["bm25_rank"] is not None:
                score += self._rrf_score(
                    result["bm25_rank"],
                    k
                )

            if result["semantic_rank"] is not None:
                score += self._rrf_score(
                    result["semantic_rank"],
                    k
                )

            result["rrf_score"] = score

        return sorted(
            combined.values(),
            key=lambda result: result["rrf_score"],
            reverse=True
        )

    def _rrf_score(
        self,
        rank: int,
        k: int
    ) -> float:

        return 1 / (k + rank)

    def _get_chunk_id(self, chunk):

        return (
            chunk.file_path,
            chunk.start_line,
            chunk.end_line,
            chunk.name
        )


def load_hybrid_search():

    return HybridSearch()


