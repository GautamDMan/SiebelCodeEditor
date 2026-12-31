import os
import ssl
from urllib.parse import quote

import httpx

TYPES = ["Business Service", "Business Component", "Applet", "Application"]


class Siebel:
    def __init__(self, url, user, password):
        ca = os.getenv("SIEBEL_CA_BUNDLE")
        self.http = httpx.Client(
            auth=(user, password),
            verify=ssl.create_default_context(cafile=ca) if ca else True,
            timeout=60,
        )
        self.base = url.rstrip("/")

    def _url(self, *parts):
        if any(p in ("", ".", "..") for p in parts):
            raise ValueError("Invalid name")
        return "/".join([self.base, "workspace", *(quote(p, safe="") for p in parts)])

    def _list(self, url, **params):
        params.update(uniformresponse="y", childlinks="None")
        r = self.http.get(url, params=params)
        if r.status_code == 404 and "no record" in r.text.lower():
            return []
        r.raise_for_status()
        return r.json().get("items", [])

    def test(self):
        self._list(self._url("MAIN", "Business Service"), fields="Name", PageSize=1)

    def objects(self, ws, kind, search):
        safe = search.replace("'", "''")
        return [o["Name"] for o in self._list(
            self._url(ws, kind), fields="Name", PageSize=100,
            searchspec=f"[Name] LIKE '{safe}*'")]

    def scripts(self, ws, kind, name):
        rows = self._list(self._url(ws, kind, name, f"{kind} Server Script"),
                          fields="Name,Script", PageSize=100)
        return {s["Name"]: s.get("Script", "") for s in rows}

    def save(self, ws, kind, name, method, script):
        url = self._url(ws, kind, name, f"{kind} Server Script", method)
        self.http.put(url, json={"Name": method, "Script": script}).raise_for_status()
