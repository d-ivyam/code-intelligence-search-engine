from dataclasses import dataclass
from typing import Optional


@dataclass
class CodeChunk:
    name: str
    type: str
    code: str
    start_line: int
    end_line: int
    file_path: str
    language: str
    class_name: Optional[str] = None

if __name__ == "__main__":
    chunk = CodeChunk(
        name="add",
        type="function",
        code="def add(a, b):\n    return a + b",
        start_line=1,
        end_line=2
    )

    print(chunk)