from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel

from ..auth.sessions import connected
from ..siebel import scripts
from ..siebel.client import TYPES
from ..siebel.workspace import ManualProvider

router = APIRouter(prefix="/api")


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


@router.get("/config")
def config(s=Depends(connected)):
    return {"types": TYPES, "server": s["server"],
            "workspace": ManualProvider(s["webtools"]).info()}


@router.get("/objects")
def objects(ws: str, kind: str, search: str = "", s=Depends(connected)):
    check(kind)
    return s["siebel"].objects(ws, kind, search)


@router.get("/scripts")
def get_scripts(ws: str, kind: str, name: str, s=Depends(connected)):
    check(kind)
    return s["siebel"].scripts(ws, kind, name)


@router.put("/script")
def save(v: Save, s=Depends(connected)):
    if v.server != s["server"]:
        raise HTTPException(409, "You switched server in another tab. Reload this page.")
    check(v.kind)
    scripts.push(s["siebel"], v.ws, v.kind, v.name, v.method, v.original, v.script)
    return {"ok": True}
