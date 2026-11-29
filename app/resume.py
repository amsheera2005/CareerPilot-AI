from io import BytesIO
from pypdf import PdfReader

def extract_text(filename: str, data: bytes) -> str:
    name = filename.lower()
    if name.endswith(".pdf"):
        reader = PdfReader(BytesIO(data))
        text = "\n".join(page.extract_text() or "" for page in reader.pages)
    elif name.endswith(".txt"):
        text = data.decode("utf-8", errors="replace")
    else:
        raise ValueError("Only PDF and TXT resumes are supported.")
    if not text.strip():
        raise ValueError("No readable text found in the uploaded file.")
    return text[:100_000]
