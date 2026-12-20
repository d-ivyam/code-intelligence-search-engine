from ingestion.parser import ingest_repository
from retrieval.bm25 import build_index_from_chunks
from retrieval.semantic import build_semantic_index_from_chunks


class Indexer:

    def build(self, repo_path: str):

        if not repo_path.strip():
            raise ValueError(
                "Repository path should not be empty"
            )

        chunks = ingest_repository(repo_path)

        if not chunks:
            raise ValueError(
                "No code chunks found"
            )

        build_index_from_chunks(chunks)
        build_semantic_index_from_chunks(chunks)

        return len(chunks)


def load_indexer():

    return Indexer()


if __name__ == "__main__":

    indexer = load_indexer()

    count = indexer.build(
        "../test-repo"
    )

    print(
        f"Indexed {count} code chunks"
    )