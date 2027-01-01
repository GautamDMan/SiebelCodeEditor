"""Local demo: fake Gerrit and fake Siebel. Nothing real is contacted or saved.

Run:  uv run python demo.py     Sign in: demo / demo
"""
import os

import uvicorn
from fastapi import HTTPException

os.environ["ADMIN_GIT_USERS"] = "demo"

from editor import servers
from editor.auth import gerrit
from editor.main import app
from editor.routes import servers as server_routes


BAD = """function SubmitOrder (Inputs, Outputs)
{
\tvar oBO = TheApplication().GetBusObject("Account");
\tvar oBC = oBO.GetBusComp("Account");
\toBC.ExecuteQuery();
\tsName = oBC.GetFieldValue("Name");
\tvar url = "http://dev-host/api";
}
"""


def fake_login(username, password):
    if (username, password) != ("demo", "demo"):
        raise HTTPException(401, "Demo mode: use demo / demo")
    return "demo"


def method(name):
    return (f"function {name} (Inputs, Outputs)\n{{\n"
            f"\t// Dummy script for {name}\n"
            '\tOutputs.SetProperty("Status", "OK");\n}\n')


SCRIPTS = {
    (kind, name): {m: method(m) for m in methods}
    for kind, name, methods in [
        ("Business Service", "Demo Order Service", ["Service_PreInvokeMethod", "SubmitOrder"]),
        ("Business Service", "Demo Utility Service", ["Service_PreInvokeMethod"]),
        ("Business Component", "Demo Account", ["BusComp_PreWriteRecord"]),
        ("Applet", "Demo Account Form Applet", ["WebApplet_PreInvokeMethod"]),
        ("Application", "Demo Application", ["Application_Start"]),
    ]
}

SCRIPTS["Business Service", "Demo Order Service"]["SubmitOrder"] = BAD


class FakeSiebel:
    def __init__(self, url, user, password):
        if (user, password) != ("demo", "demo"):
            raise HTTPException(400, "Demo mode: use demo / demo")

    def test(self):
        pass

    def objects(self, ws, kind, search):
        return [n for k, n in SCRIPTS
                if k == kind and n.lower().startswith(search.lower())]

    def scripts(self, ws, kind, name):
        found = dict(SCRIPTS.get((kind, name), {}))
        if ws.upper() == "MAIN":  # an "older" copy, so Compare has something to show
            found = {m: method(m) for m in found}
        return found

    def save(self, ws, kind, name, method_name, script):
        SCRIPTS[kind, name][method_name] = script


store = {"Demo Server": {"url": "https://demo.invalid/siebel/v1.0", "webtools": ""}}

gerrit.authenticate = fake_login
server_routes.Siebel = FakeSiebel
servers.load = lambda: dict(store)


def save_servers(data):
    store.clear()
    store.update(data)


servers.save = save_servers

if __name__ == "__main__":
    uvicorn.run(app, host="127.0.0.1", port=8000)
