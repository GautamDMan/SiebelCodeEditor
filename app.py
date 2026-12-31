from pathlib import Path

import httpx
from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import FileResponse, JSONResponse
from pydantic import BaseModel
from starlette.middleware.trustedhost import TrustedHostMiddleware

from siebel import TYPES, Siebel
from workspace import ManualProvider

load_dotenv()
app = FastAPI()
app.add_middleware(TrustedHostMiddleware, allowed_hosts=["localhost", "127.0.0.1"])
siebel = Siebel()
workspaces = ManualProvider()


class Save(BaseModel):
    ws: str
    kind: str
    name: str
    method: str
    original: str
    script: str


def check(kind):
    if kind not in TYPES:
        raise HTTPException(400, "Unknown object type")


@app.exception_handler(httpx.HTTPError)
def siebel_error(request: Request, exc: httpx.HTTPError):
    res = getattr(exc, "response", None)
    detail = f"Siebel returned {res.status_code}: {res.text[:500]}" if res is not None else f"Cannot reach Siebel: {exc}"
    return JSONResponse({"detail": detail}, status_code=502)


@app.exception_handler(ValueError)
def bad_value(request: Request, exc: ValueError):
    return JSONResponse({"detail": str(exc)}, status_code=400)


@app.get("/")
def index():
    return FileResponse(Path(__file__).parent / "static" / "index.html")


@app.get("/api/config")
def config():
    return {"types": TYPES, "workspace": workspaces.info()}


@app.get("/api/objects")
def objects(ws: str, kind: str, search: str = ""):
    check(kind)
    return siebel.objects(ws, kind, search)


@app.get("/api/scripts")
def scripts(ws: str, kind: str, name: str):
    check(kind)
    return siebel.scripts(ws, kind, name)


@app.put("/api/script")
def save(s: Save):
    check(s.kind)
    if s.ws.strip().upper() == "MAIN":
        raise HTTPException(403, "MAIN is read only. Open a developer workspace.")
    server = siebel.scripts(s.ws, s.kind, s.name)
    if s.method not in server:
        raise HTTPException(404, "Method no longer exists in Siebel")
    if server[s.method].replace("\r\n", "\n") != s.original.replace("\r\n", "\n"):
        raise HTTPException(409, "The script changed in Siebel. Copy your edits, then pull again.")
    siebel.save(s.ws, s.kind, s.name, s.method, s.script)
    return {"ok": True}
