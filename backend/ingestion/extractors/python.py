from models.code_chunk import CodeChunk
from ingestion.utils import get_node_text

def find_functions(node):
    functions = []

    if node.type == "function_definition":
        functions.append(node) 

    for child in node.children:
        functions.extend(find_functions(child))

    return functions

def find_classes(node):
    classes = []

    if node.type == "class_definition":
        classes.append(node)

    for child in node.children:
        classes.extend(find_classes(child))

    return classes


def get_containing_class(node, code):
    current = node.parent 

    while current is not None:

        if current.type == "class_definition":
            name_node = current.child_by_field_name("name") 

            if name_node:
                return get_node_text(name_node, code)
            return None

        current = current.parent
    return None



def get_function_name(node, code):
    name_node = node.child_by_field_name("name") 

    if name_node is None:
        return None

    return get_node_text(name_node, code)

def get_class_name(node, code):
    node_name = node.child_by_field_name("name")

    if node_name is None:
        return None

    return get_node_text(node_name, code)

def extract_function(node, code, file_path):
    class_name = get_containing_class(node, code)

    return CodeChunk(
            name=get_function_name(node, code),
            type="method" if class_name else "function",
            code=get_node_text(node, code),
            start_line=node.start_point.row+1,
            end_line=node.end_point.row+1,
            file_path=file_path,
            language="python",
            class_name=class_name,
            
    )

def extract_class(node, code, file_path):
    return CodeChunk(
                name=get_class_name(node, code),
                type="class",
                code=get_node_text(node, code),
                start_line=node.start_point.row+1,
                end_line=node.end_point.row+1,
                file_path=file_path,
                language="python",
                class_name=None,
                
        )