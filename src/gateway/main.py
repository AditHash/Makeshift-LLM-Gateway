from fastapi import Depends, FastAPI, HTTPException
from fastapi.responses import StreamingResponse

from gateway.auth import require_api_key
from gateway.router import resolve, route
from gateway.schemas import UnifiedRequest, UnifiedResponse

app = FastAPI()


def _sse(adapter, provider_request):
    for chunk in adapter.stream(provider_request):
        yield f"data: {chunk.model_dump_json()}\n\n"


@app.post("/v1/chat")
def chat(request: UnifiedRequest, _caller: dict = Depends(require_api_key)):
    try:
        if request.stream:
            adapter, provider_request = resolve(request)
            return StreamingResponse(_sse(adapter, provider_request), media_type="text/event-stream")
        return route(request)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
