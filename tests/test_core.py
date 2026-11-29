from app.skills import extract_skills
from app.matching import skill_gap
from app.retrieval import rank_jobs

def test_extract_skills():
    assert "python" in extract_skills("Built APIs with Python and FastAPI")

def test_skill_gap():
    result = skill_gap("Python SQL", "Python Docker SQL")
    assert result["matched_skills"] == ["python", "sql"]
    assert result["missing_skills"] == ["docker"]

def test_rank_jobs():
    jobs = [
        {"id": 1, "role": "Python backend engineer", "company": "A", "description": "FastAPI SQL"},
        {"id": 2, "role": "Graphic designer", "company": "B", "description": "Brand design"}
    ]
    ranked = rank_jobs("Python FastAPI backend SQL", jobs)
    assert ranked[0]["id"] == 1
