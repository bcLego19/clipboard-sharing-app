import secrets

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

app = FastAPI()

# 56 characters: letters and digits, minus look alike characters (0, O, I, l)
ALPHABET = "ABCDEFGHJKLMNPQRSTUVWXYZabcdefghijkmnpqrstuvwxyz23456789"
assert len(ALPHABET) == 56

CODE_LENGTH = 6
TTL_SECONDS = 600

# Temporary stand-in for redis
clips: dict[str, str] = {}

class ClipIn(BaseModel):
    text: str = Field(..., min_length=1, max_length=300)

def make_code() -> str:
    return "".join(secrets.choice(ALPHABET) for _ in range(CODE_LENGTH))

@app.get("/")
async def read_root():
    return {"message": "Hello, World!"}

@app.post("/clips", status_code=201)
async def create_clip(clip: ClipIn):
    code = make_code()
    while code in clips:
        code = make_code()
    clips[code] = clip.text
    return {"code": code, "expires_in": TTL_SECONDS}

@app.get("/clips/{code}")
async def read_clip(code: str):
    text = clips.pop(code, None)
    if text is None:
        raise HTTPException(status_code=404, detail="Not found, expired, or already used")
    return {"text": text}