import re

SKILL_TERMS = [
    "python", "java", "c++", "javascript", "typescript", "sql", "postgresql",
    "mysql", "mongodb", "fastapi", "flask", "django", "rest api", "docker",
    "kubernetes", "aws", "azure", "gcp", "git", "linux", "pandas", "numpy",
    "scikit-learn", "pytorch", "tensorflow", "machine learning", "deep learning",
    "nlp", "自然语言处理", "llm", "rag", "langchain", "transformers",
    "information retrieval", "embeddings", "vector database", "redis",
    "react", "node.js", "html", "css", "streamlit", "opencv", "computer vision",
    "data structures", "algorithms", "system design"
]

def extract_skills(text: str) -> list[str]:
    source = text.lower()
    found = []
    for skill in SKILL_TERMS:
        pattern = r"(?<![a-z0-9+#])" + re.escape(skill) + r"(?![a-z0-9+#])"
        if re.search(pattern, source):
            found.append(skill)
    return sorted(set(found))
