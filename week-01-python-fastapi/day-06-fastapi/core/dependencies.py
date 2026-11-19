from fastapi import APIRouter, HTTPException, Depends


from core.dependencies import verify_api_key


@router.get(
    "/",
    response_model=list[PromptResponse],
    dependencies=[Depends(verify_api_key)]
)
def get_prompts():
    return prompt_service.get_all_prompts()
