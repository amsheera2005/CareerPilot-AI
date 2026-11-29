import requests
from .config import LLM_API_KEY, LLM_BASE_URL, LLM_MODEL

def generate_answer(question: str, context: str) -> str | None:
    if not LLM_API_KEY:
        return None
    response = requests.post(
        f"{LLM_BASE_URL}/chat/completions",
        headers={"Authorization": f"Bearer {LLM_API_KEY}"},
        json={
            "model": LLM_MODEL,
            "messages": [
                {"role": "system", "content": "You are a practical career coach. Use only the supplied context when making claims about the candidate. Be explicit when information is missing."},
                {"role": "user", "content": f"Context:\n{context[:12000]}\n\nQuestion: {question}"}
            ],
            "temperature": 0.3
        },
        timeout=45
    )
    response.raise_for_status()
    return response.json()["choices"][0]["message"]["content"].strip()
