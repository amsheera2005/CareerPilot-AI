def rank_jobs(resume_text: str, jobs: list[dict]) -> list[dict]:
    if not jobs:
        return []
    documents = [resume_text] + [
        f"{job['role']} {job['company']} {job['description']}" for job in jobs
    ]
    try:
        from sklearn.feature_extraction.text import TfidfVectorizer
        from sklearn.metrics.pairwise import cosine_similarity
        matrix = TfidfVectorizer(stop_words="english", ngram_range=(1, 2)).fit_transform(documents)
        scores = cosine_similarity(matrix[0:1], matrix[1:]).flatten()
    except (ImportError, ValueError):
        resume_terms = set(resume_text.lower().split())
        scores = []
        for doc in documents[1:]:
            terms = set(doc.lower().split())
            scores.append(len(resume_terms & terms) / max(1, len(terms)))
    ranked = []
    for job, score in zip(jobs, scores):
        item = dict(job)
        item["match_score"] = round(float(score), 4)
        ranked.append(item)
    return sorted(ranked, key=lambda item: item["match_score"], reverse=True)
