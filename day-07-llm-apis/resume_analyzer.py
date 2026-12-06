
from pydantic import BaseModel


class ResumeAnalysis(BaseModel):
    name: str
    experience_years: int
    skills: list[str]
    education: str
    suitable_for_devops: bool
