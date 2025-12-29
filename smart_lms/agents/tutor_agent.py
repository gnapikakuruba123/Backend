from utils.gemini_client import generate

def generate_summary(content: str) -> str:
    prompt = f"""
    Summarize the following educational content clearly and concisely.

    Content:
    {content}
    """
    return generate(prompt)

def tutor_chat(summary: str, question: str) -> str:
    prompt = f"""
    You are a tutor.
    Answer the question strictly based on the summary.
    If the answer is not present, say "Not available in the provided material".

    Summary:
    {summary}

    Question:
    {question}
    """
    return generate(prompt)
