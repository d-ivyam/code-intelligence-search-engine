class ContextBuilder:

    def build(self, results):

        context = []

        # Map class name -> retrieved method chunks
        methods_by_class = {}

        for chunk, score in results:

            if chunk.type == "method" and chunk.class_name:

                methods_by_class.setdefault(
                    chunk.class_name,
                    []
                ).append(chunk)

        processed_classes = set()

        for chunk, score in results:

            # class handling

            if chunk.type == "class":

                # If this class has a retrieved method,
                # represent the class using the relevant method
                # instead of dumping the entire class again.
                if chunk.name in methods_by_class:

                    methods = methods_by_class[chunk.name]

                    # Use the first retrieved method.
                    # The order comes from the reranker.
                    method = methods[0]

                    context.append(
                        f"""File: {method.file_path}
Class: {chunk.name}
Method: {method.name}
Lines: {method.start_line}-{method.end_line}

```text
{method.code}
```"""
                    )

                    processed_classes.add(chunk.name)

                else:

                    # No method from this class was retrieved,
                    # so keep the complete class.
                    context.append(
                        f"""File: {chunk.file_path}
Class: {chunk.name}
Lines: {chunk.start_line}-{chunk.end_line}

```text
{chunk.code}
```"""
                    )

                continue

            
            # method handling

            if chunk.type == "method":

                # If its parent class was already represented
                # when we processed the class chunk, don't add
                # the method a second time.
                if chunk.class_name in processed_classes:
                    continue

                context.append(
                    f"""File: {chunk.file_path}
Class: {chunk.class_name}
Method: {chunk.name}
Lines: {chunk.start_line}-{chunk.end_line}

```text
{chunk.code}
```"""
                )

                continue

            # function/rest handling

            context.append(
                f"""File: {chunk.file_path}
{chunk.type.capitalize()}: {chunk.name}
Lines: {chunk.start_line}-{chunk.end_line}

```text
{chunk.code}
```"""
            )

        return "\n\n".join(context)


def load_context_builder():

    return ContextBuilder()


if __name__ == "__main__":

    from retrieval.retriever import load_retriever

    retriever = load_retriever()
    builder = load_context_builder()

    results = retriever.search(
        "retrieve user by id",
        limit=5
    )

    context = builder.build(results)

    print("\n--- CONTEXT ---")
    print(context)