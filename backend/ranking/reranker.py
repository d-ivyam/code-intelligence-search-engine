from sentence_transformers import CrossEncoder


class Reranker:

    def __init__(
        self,
        model_name="cross-encoder/ms-marco-MiniLM-L-6-v2"
    ):

        self.model = CrossEncoder(model_name)

    def rerank(
        self,
        query: str,
        candidates,
        limit: int = 5
    ):

        if not query.strip():
            raise ValueError(
                "Query should not be empty"
            )

        if limit <= 0:
            raise ValueError(
                "Limit must be greater than 0"
            )

        if not candidates:
            return []

        pairs = []

        for chunk, _ in candidates:

            metadata = f"""
Name: {chunk.name}
Type: {chunk.type}
Class: {chunk.class_name or ""}
Language: {chunk.language}
File: {chunk.file_path}

Code:
{chunk.code}
"""

            pairs.append(
                (
                    query,
                    metadata
                )
            )

        scores = self.model.predict(pairs)

        reranked = []

        for (chunk, _), score in zip(
            candidates,
            scores
        ):

            reranked.append(
                (chunk, float(score))
            )

        reranked.sort(
            key=lambda result: result[1],
            reverse=True
        )

        return reranked[:limit]


def load_reranker():

    return Reranker()


if __name__ == "__main__":

    from retrieval.hybrid import load_hybrid_search

    hybrid = load_hybrid_search()

    candidates = hybrid.search(
        "retrieve user by id",
        limit=5
    )

    reranker = load_reranker()

    results = reranker.rerank(
        "retrieve user by id",
        candidates,
        limit=5
    )

    print("\n--- RERANKED ---")

    for chunk, score in results:

        print(
            f"{score:.4f} | "
            f"{chunk.name} | "
            f"{chunk.file_path}"
        )