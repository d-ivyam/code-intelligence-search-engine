import numpy as np
from pathlib import Path
from sentence_transformers import SentenceTransformer
from models.code_chunk import CodeChunk
import pickle
import faiss


CACHE_PATH = Path("cache")

EMBEDDINGS_PATH = CACHE_PATH / "code_embeddings.npy"
CHUNKS_PATH = CACHE_PATH / "code_chunks.pkl"
FAISS_INDEX_PATH = CACHE_PATH / "code.index"


class SemanticSearch:

    def __init__(self, model_name="all-MiniLM-L6-v2"):

        self.model = SentenceTransformer(model_name)

        self.embeddings = None
        self.chunks = None
        self.index = None

    def generate_embedding(self, text: str) -> np.ndarray:

        text = text.strip()

        if not text:
            raise ValueError("Text should not be empty")

        embedding = self.model.encode(
            [text],
            convert_to_numpy=True
        )

        return embedding.astype("float32")[0]

    def build_embeddings(
        self,
        chunks: list[CodeChunk]
    ):

        valid_chunks = []
        texts = []

        for chunk in chunks:

            text = chunk.code.strip()

            if not text:
                continue

            valid_chunks.append(chunk)
            texts.append(text)

        if not texts:
            raise ValueError("No valid code chunks found")

        self.chunks = valid_chunks

        self.embeddings = self.model.encode(
            texts,
            batch_size=128,
            show_progress_bar=True,
            convert_to_numpy=True
        ).astype("float32")

        CACHE_PATH.mkdir(
            parents=True,
            exist_ok=True
        )

        np.save(
            EMBEDDINGS_PATH,
            self.embeddings
        )

        self.save_chunks()
        self.build_index()

        return self.embeddings

    def build_index(self):

        if self.embeddings is None:
            raise ValueError("Embeddings are not loaded")

        embeddings = self.embeddings.copy()

        faiss.normalize_L2(embeddings)

        dimension = embeddings.shape[1]

        self.index = faiss.IndexFlatIP(dimension)

        self.index.add(embeddings)

        faiss.write_index(
            self.index,
            str(FAISS_INDEX_PATH)
        )

    def search(
        self,
        query: str,
        limit: int = 5
    ):

        if self.index is None:
            raise ValueError("FAISS index is not loaded")

        if self.chunks is None:
            raise ValueError("Chunks are not loaded")

        if limit <= 0:
            raise ValueError("Limit must be greater than 0")

        query_embedding = self.generate_embedding(query)

        query_embedding = query_embedding.reshape(1, -1)

        faiss.normalize_L2(query_embedding)

        limit = min(limit, self.index.ntotal)

        scores, indices = self.index.search(
            query_embedding,
            limit
        )

        results = []

        for score, index in zip(scores[0], indices[0]):

            if index == -1:
                continue

            results.append(
                (
                    self.chunks[index],
                    float(score)
                )
            )

        return results

    def save_chunks(self):

        with open(CHUNKS_PATH, "wb") as f:
            pickle.dump(
                self.chunks,
                f
            )

    def load(self):

        if not EMBEDDINGS_PATH.exists():
            raise FileNotFoundError(
                f"Embeddings not found: {EMBEDDINGS_PATH}"
            )

        if not CHUNKS_PATH.exists():
            raise FileNotFoundError(
                f"Chunks not found: {CHUNKS_PATH}"
            )

        if not FAISS_INDEX_PATH.exists():
            raise FileNotFoundError(
                f"FAISS index not found: {FAISS_INDEX_PATH}"
            )

        self.embeddings = np.load(
            EMBEDDINGS_PATH
        )

        with open(CHUNKS_PATH, "rb") as f:
            self.chunks = pickle.load(f)

        self.index = faiss.read_index(
            str(FAISS_INDEX_PATH)
        )

        if len(self.embeddings) != len(self.chunks):
            raise ValueError(
                "Number of embeddings does not match "
                "number of chunks"
            )

        if self.index.ntotal != len(self.chunks):
            raise ValueError(
                "FAISS index size does not match "
                "number of chunks"
            )

def build_semantic_index_from_chunks(
    chunks: list[CodeChunk]
):

    if not chunks:
        raise ValueError("No code chunks found")

    semantic = SemanticSearch()
    semantic.build_embeddings(chunks)

    return semantic


def load_semantic_index():

    semantic = SemanticSearch()
    semantic.load()

    return semantic


if __name__ == "__main__":

    semantic = load_semantic_index()

    print(
        "Loaded embeddings:",
        semantic.embeddings.shape
    )

    print(
        "Loaded chunks:",
        len(semantic.chunks)
    )

    print(
        "FAISS vectors:",
        semantic.index.ntotal
    )

    results = semantic.search(
        "retrieve user by id",
        limit=5
    )

    print("\n--- SEMANTIC SEARCH ---")

    for chunk, score in results:
        print(
            f"{score:.4f} | "
            f"{chunk.name} | "
            f"{chunk.file_path}"
        )