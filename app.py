import json
import os
import secrets
import ssl
import time
from pathlib import Path

import httpx
from dotenv import load_dotenv
from fastapi import Depends, FastAPI, HTTPException, Request, Response
from fastapi.responses import FileResponse, JSONResponse
from pydantic import BaseModel
from starlette.middleware.trustedhost import TrustedHostMiddleware

from siebel import TYPES, Siebel
from workspace import ManualProvider

load_dotenv()
app = FastAPI()
app.add_middleware(TrustedHostMiddleware, allowed_hosts=["localhost", "127.0.0.1"])
ROOT = Path(__file__).parent
SERVERS = ROOT / "servers.json"
sessions = {}  # cookie -> session, in memory only


def names(var):
    return {n.strip().lower() for n in os.getenv(var, "").split(",") if n.strip()}


def servers():
    return json.loads(SERVERS.read_text()) if SERVERS.exists() else {}


def session(request: Request):
    s = sessions.get(request.cookies.get("sid"))
    if not s or s["expires"] < time.time():
        raise HTTPException(401, "Sign in first")
    return s


def connected(s=Depends(session)):
    if "siebel" not in s:
        raise HTTPException(401, "Connect to a Siebel server")
    return s


def admin(s=Depends(session)):
    if s["user"].lower() not in names("ADMIN_GIT_USERS"):
        raise HTTPException(403, "Only an admin can change servers")


class Login(BaseModel):
    username: str
    password: str


class Server(BaseModel):
    name: str
    url: str
    webtools: str = ""


class Connect(BaseModel):
    server: str
    user: str
    password: str


@app.post("/api/login")
def login(c: Login, response: Response):
    url = os.getenv("GERRIT_URL", "").rstrip("/")
    if not url.startswith("https://"):
        raise HTTPException(500, "Set GERRIT_URL to an https:// address in .env")
    ca = os.getenv("GERRIT_CA_BUNDLE")
    try:
        r = httpx.get(url + "/a/accounts/self", auth=(c.username, c.password), timeout=30,
                      verify=ssl.create_default_context(cafile=ca) if ca else True)
    except httpx.HTTPError as e:
        raise HTTPException(502, f"Cannot reach Gerrit: {e}")
    if r.status_code in (401, 403):
        raise HTTPException(401, "Gerrit rejected that username or password")
    if r.status_code != 200:
        raise HTTPException(502, f"Gerrit returned {r.status_code}. Check GERRIT_URL.")
    # Gerrit puts a )]}' guard line before its JSON
    user = json.loads(r.text.removeprefix(")]}'")).get("username")
    if not user or user.lower() not in names("ALLOWED_GIT_USERS"):
        raise HTTPException(403, "This Gerrit user is not allowed")
    sid = secrets.token_urlsafe(32)
    sessions[sid] = {"user": user, "expires": time.time() + 8 * 3600}
    response.set_cookie("sid", sid, httponly=True, samesite="strict")
    return {"user": user}


@app.post("/api/logout")
def logout(request: Request, response: Response):
    sessions.pop(request.cookies.get("sid"), None)
    response.delete_cookie("sid")
    return {}


@app.get("/api/servers")
def list_servers(s=Depends(session)):
    return {"servers": list(servers()), "user": s["user"],
            "admin": s["user"].lower() in names("ADMIN_GIT_USERS")}


@app.post("/api/servers", dependencies=[Depends(admin)])
def add_server(v: Server):
    if not v.name.strip() or not v.url.startswith("https://"):
        raise HTTPException(400, "Enter a name and an https:// REST URL")
    if v.webtools and not v.webtools.startswith("https://"):
        raise HTTPException(400, "The Web Tools URL must start with https://")
    data = servers()
    data[v.name.strip()] = {"url": v.url, "webtools": v.webtools}
    SERVERS.write_text(json.dumps(data, indent=2))
    return {}


@app.delete("/api/servers/{name}", dependencies=[Depends(admin)])
def remove_server(name: str):
    data = servers()
    data.pop(name, None)
    SERVERS.write_text(json.dumps(data, indent=2))
    return {}


@app.post("/api/connect")
def connect(c: Connect, s=Depends(session)):
    server = servers().get(c.server)
    if not server:
        raise HTTPException(404, "Unknown server")
    client = Siebel(server["url"], c.user, c.password)
    client.test()
    s.update(siebel=client, server=c.server, webtools=server["webtools"])
    return {}


@app.get("/login")
def login_page():
    return FileResponse(ROOT / "static" / "login.html")


class Save(BaseModel):
    server: str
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
def config(s=Depends(connected)):
    return {"types": TYPES, "server": s["server"],
            "workspace": ManualProvider(s["webtools"]).info()}


@app.get("/api/objects")
def objects(ws: str, kind: str, search: str = "", s=Depends(connected)):
    check(kind)
    return s["siebel"].objects(ws, kind, search)


@app.get("/api/scripts")
def scripts(ws: str, kind: str, name: str, s=Depends(connected)):
    check(kind)
    return s["siebel"].scripts(ws, kind, name)


@app.put("/api/script")
def save(s: Save, sess=Depends(connected)):
    if s.server != sess["server"]:
        raise HTTPException(409, "You switched server in another tab. Reload this page.")
    siebel = sess["siebel"]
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
