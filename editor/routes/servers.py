from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel

from .. import servers
from ..auth.sessions import admin, is_admin, session
from ..siebel.client import Siebel

router = APIRouter(prefix="/api")


class Server(BaseModel):
    name: str
    url: str
    webtools: str = ""


class Connect(BaseModel):
    server: str
    user: str
    password: str


@router.get("/servers")
def list_servers(s=Depends(session)):
    return {"servers": list(servers.load()), "user": s["user"], "admin": is_admin(s)}


@router.post("/servers", dependencies=[Depends(admin)])
def add_server(v: Server):
    if not v.name.strip() or not v.url.startswith("https://"):
        raise HTTPException(400, "Enter a name and an https:// REST URL")
    if v.webtools and not v.webtools.startswith("https://"):
        raise HTTPException(400, "The Web Tools URL must start with https://")
    data = servers.load()
    data[v.name.strip()] = {"url": v.url, "webtools": v.webtools}
    servers.save(data)
    return {}


@router.delete("/servers/{name}", dependencies=[Depends(admin)])
def remove_server(name: str):
    data = servers.load()
    data.pop(name, None)
    servers.save(data)
    return {}


@router.post("/connect")
def connect(c: Connect, s=Depends(session)):
    server = servers.load().get(c.server)
    if not server:
        raise HTTPException(404, "Unknown server")
    client = Siebel(server["url"], c.user, c.password)
    client.test()
    s.update(siebel=client, server=c.server, webtools=server["webtools"])
    return {}
