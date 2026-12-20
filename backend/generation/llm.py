import os

from dotenv import load_dotenv
from openai import OpenAI


load_dotenv()

api_key = os.environ.get("OPENROUTER_API_KEY")

if not api_key:
    raise RuntimeError(
        "OPENROUTER_API_KEY environment variable not set"
    )


client = OpenAI(
    base_url="https://openrouter.ai/api/v1",
    api_key=api_key
)


MODEL = "openai/gpt-oss-20b:free"


class LLM:

    def answer(
        self,
        query: str,
        context: str
    ) -> str:

        if not query.strip():
            raise ValueError(
                "Query should not be empty"
            )

        if not context.strip():
            raise ValueError(
                "Context should not be empty"
            )

        prompt = f"""
You are a code intelligence assistant.

Answer the user's question using only the provided
code context.

If the context does not contain enough information
to answer the question, say so.

User question:
{query}

Code context:
{context}
"""

        response = client.chat.completions.create(
            model=MODEL,
            messages=[
                {
                    "role": "user",
                    "content": prompt
                }
            ]
        )

        return response.choices[0].message.content


def load_llm():

    return LLM()


if __name__ == "__main__":

    llm = load_llm()

    context = """
File: main.cpp
Function: createUser
Lines: 3-5

bool createUser() {
    return true;
}
"""

    answer = llm.answer(
        "What does createUser do?",
        context
    )

    print("\n--- ANSWER ---")
    print(answer)