from fastapi import FastAPI, UploadFile, File, HTTPException
from .database import db, init_db
from .schemas import JobCreate, AskRequest
from .resume import extract_text
from .skills import extract_skills
from .matching import skill_gap
from .retrieval import rank_jobs
from .llm import generate_answer

app = FastAPI(title="CareerPilot-AI", version="1.0.0",
              description="Resume analysis, job tracking, skill gaps and career Q&A.")

@app.on_event("startup")
def startup():
    init_db()

@app.get("/health")
def health():
    return {"status": "ok"}

@app.post("/resume/analyze")
async def analyze_resume(file: UploadFile = File(...)):
    try:
        content = extract_text(file.filename or "resume.txt", await file.read())
    except Exception as exc:
        raise HTTPException(status_code=400, detail=str(exc))
    skills = extract_skills(content)
    with db() as conn:
        cur = conn.execute("INSERT INTO resumes(filename, content, skills) VALUES (?, ?, ?)",
                           (file.filename or "resume", content, ",".join(skills)))
        resume_id = cur.lastrowid
    return {"resume_id": resume_id, "filename": file.filename, "text_preview": content[:1200],
            "skills": skills}

@app.get("/resumes")
def list_resumes():
    with db() as conn:
        rows = conn.execute("SELECT id, filename, skills, created_at FROM resumes ORDER BY id DESC").fetchall()
    return [dict(row) for row in rows]

@app.post("/jobs")
def add_job(job: JobCreate):
    with db() as conn:
        cur = conn.execute(
            "INSERT INTO jobs(company, role, description, url, status) VALUES (?, ?, ?, ?, ?)",
            (job.company, job.role, job.description, job.url, job.status))
        row = conn.execute("SELECT * FROM jobs WHERE id=?", (cur.lastrowid,)).fetchone()
    return dict(row)

@app.get("/jobs")
def get_jobs():
    with db() as conn:
        rows = conn.execute("SELECT * FROM jobs ORDER BY id DESC").fetchall()
    return [dict(row) for row in rows]

@app.patch("/jobs/{job_id}/status")
def update_job_status(job_id: int, status: str):
    allowed = {"saved", "applied", "interview", "rejected", "offer"}
    if status not in allowed:
        raise HTTPException(status_code=400, detail=f"status must be one of {sorted(allowed)}")
    with db() as conn:
        cur = conn.execute("UPDATE jobs SET status=? WHERE id=?", (status, job_id))
        if cur.rowcount == 0:
            raise HTTPException(status_code=404, detail="Job not found")
        row = conn.execute("SELECT * FROM jobs WHERE id=?", (job_id,)).fetchone()
    return dict(row)

@app.get("/jobs/{job_id}/gap")
def get_job_gap(job_id: int, resume_id: int):
    with db() as conn:
        job = conn.execute("SELECT * FROM jobs WHERE id=?", (job_id,)).fetchone()
        resume = conn.execute("SELECT * FROM resumes WHERE id=?", (resume_id,)).fetchone()
    if not job or not resume:
        raise HTTPException(status_code=404, detail="Job or resume not found")
    return skill_gap(resume["content"], f"{job['role']} {job['description']}")

@app.get("/jobs/recommendations")
def recommendations(resume_id: int):
    with db() as conn:
        resume = conn.execute("SELECT * FROM resumes WHERE id=?", (resume_id,)).fetchone()
        jobs = [dict(row) for row in conn.execute("SELECT * FROM jobs").fetchall()]
    if not resume:
        raise HTTPException(status_code=404, detail="Resume not found")
    return rank_jobs(resume["content"], jobs)

@app.post("/career/ask")
def ask_career(request: AskRequest):
    context = ""
    if request.resume_id is not None:
        with db() as conn:
            resume = conn.execute("SELECT content FROM resumes WHERE id=?", (request.resume_id,)).fetchone()
        if not resume:
            raise HTTPException(status_code=404, detail="Resume not found")
        context = resume["content"]
    try:
        answer = generate_answer(request.question, context) if context else generate_answer(request.question, "No resume provided.")
    except Exception as exc:
        raise HTTPException(status_code=502, detail=f"LLM request failed: {exc}")
    if answer:
        return {"answer": answer, "llm_enabled": True}
    return {"answer": "I can help with that. Add a resume and job descriptions for personalized skill-gap analysis. For tailored guidance, configure an LLM_API_KEY in the environment.", "llm_enabled": False}
