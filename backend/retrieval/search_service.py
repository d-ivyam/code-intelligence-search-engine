from retrieval.bm25 import load_index


class SearchService:

    def __init__(self):
        self.index = load_index()

    def search(self, query: str, limit=5):
        return self.index.search(
            query,
            limit
        )

if __name__ == "__main__":

    service = SearchService()

    results = service.search("create user")

    for chunk, score in results:
        print(
            f"{score:.4f} | "
            f"{chunk.name} | "
            f"{chunk.file_path}" 
        )
        