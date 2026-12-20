from retrieval.retriever import load_retriever
from generation.context_builder import load_context_builder
from generation.llm import load_llm


class CodeIntelligence:

    def __init__(self):
        self.retriever = None
        self.context_builder = load_context_builder()
        self.llm = load_llm()

    def reload_indexes(self):
        self.retriever = load_retriever()

    def ask(self, query: str, limit: int = 5):

        if not query.strip():
            raise ValueError(
                "Query should not be empty"
            )

        if self.retriever is None:
            return {
                "answer": "Codebase has not been indexed yet.",
                "sources": []
            }

        results = self.retriever.search(
            query,
            limit=limit
        )

        if not results:
            return {
                "answer": "No relevant code found.",
                "sources": []
            }

        context = self.context_builder.build(
            results
        )

        answer = self.llm.answer(
            query,
            context
        )

        sources = []

        for chunk, score in results:
            sources.append({
                "file": chunk.file_path,
                "symbol": chunk.name,
                "type": chunk.type,
                "class": chunk.class_name,
                "start_line": chunk.start_line,
                "end_line": chunk.end_line,
            })

        return {
            "answer": answer,
            "sources": sources
        }


def load_code_intelligence():
    return CodeIntelligence()