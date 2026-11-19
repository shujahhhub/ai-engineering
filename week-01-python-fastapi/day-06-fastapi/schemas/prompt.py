
from pydantic import BaseModel, Field


class PromptCreate(BaseModel):
    topic: str = Field(min_length=2, max_length=50)
    prompt: str = Field(min_length=5, max_length=500)
    active: bool = True


class PromptResponse(BaseModel):
    id: int
    topic: str
    prompt: str
    active: bool
