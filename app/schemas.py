from pydantic import BaseModel, Field, HttpUrl
from typing import Literal

class JobCreate(BaseModel):
    company: str = Field(min_length=1, max_length=120)
    role: str = Field(min_length=1, max_length=160)
    description: str = ""
    url: str = ""
    status: Literal["saved", "applied", "interview", "rejected", "offer"] = "saved"

class JobOut(JobCreate):
    id: int
    created_at: str

class AskRequest(BaseModel):
    question: str = Field(min_length=2, max_length=2000)
    resume_id: int | None = None
