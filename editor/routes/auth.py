from fastapi import APIRouter, Request, Response
from pydantic import BaseModel

from ..auth import gerrit, sessions

router = APIRouter(prefix="/api")


class Login(BaseModel):
    username: str
    password: str


@router.post("/login")
def login(c: Login, response: Response):
    user = gerrit.authenticate(c.username, c.password)
    response.set_cookie("sid", sessions.create(user), httponly=True, samesite="strict")
    return {"user": user}


@router.post("/logout")
def logout(request: Request, response: Response):
    sessions.destroy(request.cookies.get("sid"))
    response.delete_cookie("sid")
    return {}
