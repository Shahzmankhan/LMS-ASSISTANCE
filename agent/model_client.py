import ollama

MODEL = "mistral"   # or llama3.1


def run_llm(prompt: str):
    """
    Local LLM using Ollama (FREE)
    """

    response = ollama.chat(
        model=MODEL,
        messages=[
            {
                "role": "system",
                "content": "You are an LMS planning agent. Output ONLY valid JSON."
            },
            {
                "role": "user",
                "content": prompt
            }
        ]
    )

    return response["message"]["content"]