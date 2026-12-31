"""Rules for changing scripts, kept apart from the web routes."""
from fastapi import HTTPException


def push(client, ws, kind, name, method, original, script):
    if ws.strip().upper() == "MAIN":
        raise HTTPException(403, "MAIN is read only. Open a developer workspace.")
    server = client.scripts(ws, kind, name)
    if method not in server:
        raise HTTPException(404, "Method no longer exists in Siebel")
    if server[method].replace("\r\n", "\n") != original.replace("\r\n", "\n"):
        raise HTTPException(409, "The script changed in Siebel. Copy your edits, then pull again.")
    client.save(ws, kind, name, method, script)
