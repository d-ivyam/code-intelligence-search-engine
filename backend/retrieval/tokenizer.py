import re


CAMEL_CASE_PATTERN = re.compile(r"""
    [A-Z]+(?=[A-Z][a-z]|[0-9]|\b)
    | [A-Z]?[a-z]+
    | [0-9]+
""", re.VERBOSE)


def split_identifier(identifier: str) -> list[str]:

    parts = re.split(r"[_\-]+", identifier)

    result = []

    for part in parts:
        if not part:
            continue

        result.extend(CAMEL_CASE_PATTERN.findall(part))

    return result


def tokenize_code(text: str) -> list[str]:
    tokens = []

    raw_tokens = re.findall(r"[A-Za-z_][A-Za-z0-9_]*|[0-9]+", text)

    for token in raw_tokens:
      
        tokens.append(token)
        
        parts = split_identifier(token)

        for part in parts:
            if part.lower() != token.lower():
                tokens.append(part.lower())

    return tokens

if __name__ == "__main__":
    examples = [
        "get_user_by_id",
        "getUserById",
        "UserService",
        "findUser",
        "user_id",
    ]

    for example in examples:
        print(example, "->", tokenize_code(example))