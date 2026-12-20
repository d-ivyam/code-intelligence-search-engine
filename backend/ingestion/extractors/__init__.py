from ingestion.extractors import (
    python,
    javascript,
    cpp
)

EXTRACTOR_MAP = {
    ".py": python,
    ".js": javascript,
    ".cpp": cpp
}