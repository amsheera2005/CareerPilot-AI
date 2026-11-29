from .skills import extract_skills

def skill_gap(resume_text: str, job_text: str) -> dict:
    have = set(extract_skills(resume_text))
    need = set(extract_skills(job_text))
    overlap = sorted(have & need)
    missing = sorted(need - have)
    return {
        "matched_skills": overlap,
        "missing_skills": missing,
        "resume_skill_count": len(have),
        "required_skill_count": len(need),
        "coverage": round(len(overlap) / len(need), 3) if need else 0.0,
    }
