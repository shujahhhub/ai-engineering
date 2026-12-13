
from fastapi import FastAPI, HTTPException

from schemas import ChatRequest, ChatResponse
from assistant import run_assistant

app = FastAPI(
    title="AI Multi-Tool Assistant",
    description="AI assistant using Ollama, FastAPI and external APIs.",
    version="1.0.0"
)


@app.get("/")
def home():
    return {
        "message": "AI Multi-Tool Assistant API",
        "status": "running"
    }


@app.get("/health")
def health_check():
    return {"status": "healthy"}


@app.post("/chat", response_model=ChatResponse)
def chat(request: ChatRequest):
    try:
        answer, tool_used = run_assistant(request.question)

        return ChatResponse(
            question=request.question,
            answer=answer,
            tool_used=tool_used or "none"
        )

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=str(error)
        )
