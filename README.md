# CareerPilot-AI

An AI-assisted career workspace for resume parsing, skill-gap analysis, job tracking, semantic job discovery, and career Q&A.

## Features
- Upload a PDF or TXT resume and extract text.
- Extract a practical set of technical skills from resume text.
- Add and track job opportunities with role, company, description, URL, and status.
- Compare resume skills with job requirements to identify gaps.
- Rank saved jobs using TF-IDF similarity when scikit-learn is installed; includes a keyword fallback.
- Optional LLM-powered career Q&A through an OpenAI-compatible API.
- FastAPI backend, Streamlit UI, SQLite persistence, Docker support.

## Quick start
Python 3.10+ recommended.

```bash
python -m venv .venv
source .venv/bin/activate       # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env
uvicorn app.main:app --reload
```

Open API docs at http://127.0.0.1:8000/docs.

On Windows, you can start both services with one command from PowerShell:
```powershell
.\run_local.ps1
```
The script starts the API in a separate PowerShell window, waits for `/health` to return `{"status":"ok"}`, and then launches Streamlit. Keep both windows open while using the app.

Manual startup is also supported. Start the API in one terminal:
```bash
uvicorn app.main:app --reload
```
Then start Streamlit in a second terminal:
```bash
streamlit run ui/streamlit_app.py
```

Set `API_BASE_URL` if the API is not running at the default address. For optional LLM answers, set `LLM_API_KEY`, `LLM_BASE_URL`, and `LLM_MODEL` in `.env`. Without credentials, Q&A returns a grounded local response.

## Docker
```bash
docker compose up --build
```
The API is exposed on port 8000. Streamlit is exposed on port 8501.

## API overview
- `POST /resume/analyze` — upload a PDF/TXT resume.
- `POST /jobs` — save a job.
- `GET /jobs` — list saved jobs.
- `GET /jobs/recommendations` — rank jobs against a resume.
- `GET /jobs/{job_id}/gap` — compare skills.
- `POST /career/ask` — ask a career question.

## Project structure
```
app/        FastAPI routes, database, parsing, retrieval and matching
ui/         Streamlit interface
tests/      Core unit tests
```

## Current scope and limitations
This is a working MVP, not a production hiring platform. It does not scrape job boards, guarantee job freshness, provide account authentication, or retain vector-based conversational memory. Job listings are user-entered. Skill extraction uses a transparent dictionary and may miss synonyms. Validate resume content and recommendations before acting on them.

## Tests
Run `pytest`.

## License
MIT — see [LICENSE](LICENSE).
