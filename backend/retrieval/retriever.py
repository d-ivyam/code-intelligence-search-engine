from retrieval.hybrid import load_hybrid_search
from ranking.reranker import load_reranker


class Retriever:

    def __init__(self):

        self.hybrid = load_hybrid_search()
        self.reranker = load_reranker()

    def search(
        self,
        query: str,
        limit: int = 5,
    ):
        
        candidate_limit: int = 20 

        candidates = self.hybrid.search(
            query,
            candidate_limit
        )   

        return self.reranker.rerank(
            query,
            candidates,
            limit
        )


def load_retriever():

    return Retriever()


if __name__ == "__main__":

    retriever = load_retriever()

    query = "retrieve user by id"
    results = retriever.search(
        query,
        limit=5
    )

    print("\n--- RETRIEVAL ---")
    print(f"\nQuery: {query}")

    for chunk, score in results:

        print(
            f"{score:.4f} | "
            f"{chunk.name} | "
            f"{chunk.file_path}"
        )