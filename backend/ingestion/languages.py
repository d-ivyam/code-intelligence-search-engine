from tree_sitter import Language
import tree_sitter_python
import tree_sitter_javascript
import tree_sitter_cpp

PYTHON_LANGUAGE = Language(tree_sitter_python.language())
JAVASCRIPT_LANGUAGE = Language(tree_sitter_javascript.language())
CPP_LANGUAGE = Language(tree_sitter_cpp.language())

LANGUAGE_MAP = {
    ".py": PYTHON_LANGUAGE,
    ".js": JAVASCRIPT_LANGUAGE,
    ".cpp": CPP_LANGUAGE,
    ".cc": CPP_LANGUAGE,
}