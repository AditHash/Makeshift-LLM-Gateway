from fastapi import FastAPI, HTTPException

from gateway.router import route
from gateway.schemas import UnifiedRequest, UnifiedResponse

app = FastAPI()


@app.post("/v1/chat", response_model=UnifiedResponse)
def chat(request: UnifiedRequest) -> UnifiedResponse:
    try:
        return route(request)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
