import json
import os

import httpx
from fastapi import HTTPException

from ..config import names, tls


def authenticate(username, password):
    """Return the Gerrit username, or raise if sign-in is not allowed."""
    url = os.getenv("GERRIT_URL", "").rstrip("/")
    if not url.startswith("https://"):
        raise HTTPException(500, "Set GERRIT_URL to an https:// address in .env")
    try:
        r = httpx.get(url + "/a/accounts/self", auth=(username, password),
                      timeout=30, verify=tls("GERRIT_CA_BUNDLE"))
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
    return user
