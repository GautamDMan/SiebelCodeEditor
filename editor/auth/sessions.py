import secrets
import time

from fastapi import Depends, HTTPException, Request

from ..config import names

_sessions = {}  # cookie -> session, in memory only


def create(user):
    sid = secrets.token_urlsafe(32)
    _sessions[sid] = {"user": user, "expires": time.time() + 8 * 3600}
    return sid


def destroy(sid):
    _sessions.pop(sid, None)


def session(request: Request):
    s = _sessions.get(request.cookies.get("sid"))
    if not s or s["expires"] < time.time():
        raise HTTPException(401, "Sign in first")
    return s


def connected(s=Depends(session)):
    if "siebel" not in s:
        raise HTTPException(401, "Connect to a Siebel server")
    return s


def is_admin(s):
    return s["user"].lower() in names("ADMIN_GIT_USERS")


def admin(s=Depends(session)):
    if not is_admin(s):
        raise HTTPException(403, "Only an admin can change servers")
