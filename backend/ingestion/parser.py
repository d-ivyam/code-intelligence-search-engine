from tree_sitter import Parser
from ingestion.languages import LANGUAGE_MAP
from ingestion.extractors import EXTRACTOR_MAP
from ingestion.repository import get_source_files, read_file
from ingestion.utils import get_node_text

def has_parse_errors(tree):
    return tree.root_node.has_error

def parse_code(code: str, extension: str):
    language = LANGUAGE_MAP.get(extension)

    if language is None:
        raise ValueError(f"Unsupported file extension: {extension}")

    parser = Parser(language)

    tree = parser.parse(code.encode("utf-8"))

    return tree

def get_extractor(extension: str):

    extractor = EXTRACTOR_MAP.get(extension)

    if extractor is None: 
        raise ValueError(f"No extractor for extension: {extension}")

    return extractor

def print_tree(node, code, depth=0):
    print(" " * depth + node.type)
    
    for child in node.children :
        print_tree(child, code, depth+1)


def extract_chunks(tree, code, extension, file_path):
    extractor = get_extractor(extension)

    functions = extractor.find_functions(tree.root_node)
    classes = extractor.find_classes(tree.root_node)

    chunks = [] 

    for function in functions:
        chunks.append(
            extractor.extract_function(
                function, 
                code, 
                file_path)
        )

    for cls in classes:
        chunks.append(
            extractor.extract_class(
                cls, 
                code, 
                file_path)
        )

    return chunks

def ingest_repository(repo_path: str):
    source_files = get_source_files(repo_path)

    all_chunks = []

    for file_path in source_files:
        extension = file_path.suffix.lower()

        code = read_file(repo_path, file_path)

        if not code:
            print(f"Skipping empty/unreadable file: {file_path}")
            continue

        tree = parse_code(code, extension)

        if has_parse_errors(tree):
            print(f"Warning: parse errors in {file_path}")

        chunks = extract_chunks(
            tree, 
            code, 
            extension,
            str(file_path)
        )

        all_chunks.extend(chunks)

    return all_chunks



# if __name__ == "__main__":
#     py_code = """
# class UserService:
#     def create_user(self):
#         return True

#     def delete_user(self):
#         return True

# def add(a, b):
#     return a + b
# """
#     py_tree = parse_code(py_code, ".py")
#     py_chunks = extract_chunks(
#         py_tree, 
#         py_code, 
#         ".py", 
#         "test-repo/main.py" 
#     )

#     print("---PYTHON CHUNKS---")
#     for chunk in py_chunks:
#         print(chunk)

#     js_code = """
# class UserService {
#     createUser() {
#         return true;
#     }
# }

# function add(a, b) {
#     return a + b;
# }
# """

#     js_tree = parse_code(js_code, ".js")
#     js_chunks = extract_chunks(
#         js_tree,
#         js_code,
#         ".js",
#         "test-repo/main.js"
#     )

#     print("---JAVASCRIPT CHUNKS---")
#     for chunk in js_chunks:
#         print(chunk)


if __name__ == "__main__":
    chunks = ingest_repository("../test-repo")

    print(f"Found {len(chunks)} chunks")

    for chunk in chunks:
        print(chunk)

#     cpp_code = """
# class UserService {
# public:
#     bool createUser() {
#         return true;
#     }
# };

# int add(int a, int b) {
#     return a + b;
# }
# """

# cpp_tree = parse_code(cpp_code, ".cpp")

# cpp_chunks = extract_chunks(
#     cpp_tree,
#     cpp_code,
#     ".cpp",
#     "test-repo/main.cpp"
# )

# print("--- C++ CHUNKS ---")

# for chunk in cpp_chunks:
#    print(chunk)


        

            