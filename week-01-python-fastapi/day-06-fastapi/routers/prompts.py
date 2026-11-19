
from fastapi import APIRouter, HTTPException
from schemas.prompt import PromptCreate, PromptResponse
from services import prompt_service

router = APIRouter(
    prefix="/prompts",
    tags=["Prompts"]
)


@router.get("/", response_model=list[PromptResponse])
def get_prompts():
    return prompt_service.get_all_prompts()


@router.get("/{prompt_id}", response_model=PromptResponse)
def get_prompt(prompt_id: int):
    prompt = prompt_service.find_prompt(prompt_id)

    if prompt is None:
        raise HTTPException(
            status_code=404,
            detail="Prompt not found"
        )

    return prompt


@router.post(
    "/",
    response_model=PromptResponse,
    status_code=201
)
def create_prompt(prompt: PromptCreate):
    return prompt_service.create_prompt(prompt)
