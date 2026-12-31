import httpx
from fastapi import FastAPI, Request
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from starlette.middleware.trustedhost import TrustedHostMiddleware

from .config import STATIC
from .routes import ai, analysis, auth, repository, servers

app = FastAPI()
app.add_middleware(TrustedHostMiddleware, allowed_hosts=["localhost", "127.0.0.1"])
for module in (auth, servers, repository, analysis, ai):
    app.include_router(module.router)
app.mount("/static", StaticFiles(directory=STATIC), name="static")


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
    return FileResponse(STATIC / "index.html")


@app.get("/login")
def login_page():
    return FileResponse(STATIC / "login.html")
