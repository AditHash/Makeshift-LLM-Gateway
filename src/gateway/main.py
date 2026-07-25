import sqlite3

from fastapi import Depends, FastAPI, HTTPException
from fastapi.responses import StreamingResponse
from pydantic import BaseModel

from gateway.auth import require_api_key, require_user
from gateway.keys import generate_key
from gateway.router import resolve, route
from gateway.schemas import UnifiedRequest, UnifiedResponse
from gateway.session import create_access_token
from gateway.users import create_user, verify_user

app = FastAPI(
    title="Makeshift LLM Gateway",
    description=(
        "A unified API in front of Groq, Mistral, and Gemini. Two auth "
        "layers: a JWT from /v1/login (protects the user-management "
        "endpoints) and a virtual API key from /v1/keys (protects /v1/chat)."
    ),
    version="0.1.0",
)


def _sse(adapter, provider_request):
    for chunk in adapter.stream(provider_request):
        yield f"data: {chunk.model_dump_json()}\n\n"


@app.post(
    "/v1/chat",
    response_model=UnifiedResponse,
    tags=["gateway"],
    summary="Send a chat request through the gateway",
    description=(
        'model must be "<provider>/<model>", e.g. "groq/openai/gpt-oss-120b", '
        '"mistral/mistral-large-latest", or "gemini/gemini-3.5-flash". Set '
        "stream=true for an SSE response (Groq only for now). Requires a "
        "virtual API key from POST /v1/keys."
    ),
)
def chat(request: UnifiedRequest, _caller: dict = Depends(require_api_key)):
    try:
        if request.stream:
            adapter, provider_request = resolve(request)
            return StreamingResponse(_sse(adapter, provider_request), media_type="text/event-stream")
        return route(request)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


class SignupRequest(BaseModel):
    username: str
    password: str


class SignupResponse(BaseModel):
    username: str


class LoginRequest(BaseModel):
    username: str
    password: str


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"


class KeyResponse(BaseModel):
    api_key: str


@app.post(
    "/v1/signup",
    status_code=201,
    response_model=SignupResponse,
    tags=["users"],
    summary="Create a user account",
)
def signup(request: SignupRequest):
    try:
        create_user(request.username, request.password)
    except sqlite3.IntegrityError:
        raise HTTPException(status_code=409, detail="Username already taken")
    return SignupResponse(username=request.username)


@app.post(
    "/v1/login",
    response_model=TokenResponse,
    tags=["users"],
    summary="Log in and get a session token",
    description="Returns a JWT (1 hour TTL). Use it as a Bearer token on POST /v1/keys — not on /v1/chat.",
)
def login(request: LoginRequest):
    user = verify_user(request.username, request.password)
    if user is None:
        raise HTTPException(status_code=401, detail="Invalid username or password")
    return TokenResponse(access_token=create_access_token(user))


@app.post(
    "/v1/keys",
    response_model=KeyResponse,
    tags=["users"],
    summary="Mint a new virtual API key",
    description="Requires a JWT from POST /v1/login. Returns a virtual key (sk-...) shown once — use it as a Bearer token on /v1/chat.",
)
def create_key(user: dict = Depends(require_user)):
    return KeyResponse(api_key=generate_key(user["id"]))
