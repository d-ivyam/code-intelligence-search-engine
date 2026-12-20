from pydantic import BaseModel


class CodeChunk(BaseModel):
    id: str
    content: str
    file_path: str
    language: str

    start_line: int
    end_line: int

    symbol_name: str | None = None
    symbol_type: str | None = None