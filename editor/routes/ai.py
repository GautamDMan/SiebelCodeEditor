"""AI review and fixes from a model served by Foundry Local on this machine."""
import os
import re
from typing import Literal
from urllib.parse import urlparse

import httpx
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field

from ..auth.sessions import connected

router = APIRouter(prefix="/api")

SYSTEM = "You are a Siebel CRM eScript reviewer. eScript is like JavaScript with typed variables."
ASK = {
    "review": "Review this server script. List bugs, performance problems and risks with line "
              "numbers, and say how to fix each. Do not rewrite the whole script.",
    "fix": "Fix the problems in this server script without changing what it does. Return only the "
           "complete corrected script in one code block.",
}


class Request(BaseModel):
    mode: Literal["review", "fix"]
    script: str = Field(max_length=40000)
    findings: list[str] = []


@router.post("/ai", dependencies=[Depends(connected)])
def ai(v: Request):
    url = os.getenv("FOUNDRY_URL", "http://127.0.0.1:5273").rstrip("/")
    model = os.getenv("FOUNDRY_MODEL", "")
    if urlparse(url).hostname not in ("127.0.0.1", "localhost"):
        raise HTTPException(500, "FOUNDRY_URL must point to this machine")
    if not model:
        raise HTTPException(500, "Set FOUNDRY_MODEL in .env to your model ID")
    prompt = f"{ASK[v.mode]}\n\nStatic checks reported:\n" + "\n".join(v.findings[:30])
    prompt += f"\n\nScript:\n```javascript\n{v.script}\n```"
    try:
        r = httpx.post(url + "/v1/chat/completions", timeout=600, trust_env=False, json={
            "model": model, "temperature": 0.1, "max_tokens": 4096,
            "messages": [{"role": "system", "content": SYSTEM},
                         {"role": "user", "content": prompt}]})
        r.raise_for_status()
        choice = r.json()["choices"][0]
        text = choice["message"]["content"]
    except (httpx.HTTPError, KeyError, IndexError) as e:
        raise HTTPException(502, f"Foundry Local request failed: {e}")
    if v.mode == "review":
        return {"text": text}
    code = re.search(r"```[\w]*\n(.*?)```", text, re.S)
    if choice.get("finish_reason") == "length" or not code:
        raise HTTPException(502, "The model did not return a complete script. Try again or use a larger model.")
    return {"text": code.group(1)}
