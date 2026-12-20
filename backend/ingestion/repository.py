from pathlib import Path

SUPPORTED_EXTENSIONS = {
    ".py",
    ".js",
    ".jsx",
    ".ts",
    ".tsx",
    ".java",
    ".cpp",
    ".cc",
    ".c",
    ".h",
    ".hpp",
    ".go",
    ".rs",
}

IGNORED_DIRECTORIES = {
    ".git",
    ".venv",
    "node_modules",
    "__pycache__",
    "dist",
    "build",
}

def get_source_files(repo_path: str) -> list[Path]:
    repo = Path(repo_path)

    if not repo.exists():
        raise ValueError(f"Repository does not exist: {repo}")

    if not repo.is_dir():
        raise ValueError(f"Repository path is not a directory: {repo}")

    files = []

    for path in repo.rglob("*"):
        if not path.is_file():
            continue

        if any(part in IGNORED_DIRECTORIES for part in path.parts):
            continue

        if path.suffix.lower() not in SUPPORTED_EXTENSIONS:
            continue

        files.append(path.relative_to(repo))

    return files

def read_file(repo_path: str, file_path: Path) -> str:
    full_path = Path(repo_path) / file_path

    try:
        return full_path.read_text(encoding="utf-8")
    except UnicodeDecodeError as e:
        print(f"UTF-8 decode error in {file_path}: {e}")
        return ""


if __name__ == "__main__":
    repo_path = "../test-repo"

    files = get_source_files(repo_path)

    for file in files:
        content = read_file(repo_path, file)

        print(f"\n--- {file} ---")
        print(content[:200])