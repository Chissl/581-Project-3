"""
main.py
Description: FastAPI entry point. Mounts the JSON API under /api and, when the
             Svelte app has been built, serves it from the same URL.
Inputs: env vars via app.config; built frontend in frontend/build (optional)
Authors: Group 12 (Will Godderz et al.)
Created: 2026-11-30
"""

from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI, Request
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles

from app.api import auth, expenses, health, household_items, households
from app.data import db
from app.services.errors import AppError

FRONTEND_BUILD = Path(__file__).resolve().parents[2] / "frontend" / "build"


@asynccontextmanager
async def lifespan(app: FastAPI):
    db.pool.open()
    db.init_schema()
    yield
    db.pool.close()


app = FastAPI(title="Roommate Manager", lifespan=lifespan)
for module in (health, auth, households, expenses, household_items):
    app.include_router(module.router, prefix="/api")


# business-layer errors become {"error": "...", "field": "..."} with the right status
@app.exception_handler(AppError)
def handle_app_error(request: Request, exc: AppError):
    return JSONResponse({"error": exc.message, "field": exc.field}, status_code=exc.status)

# in production the built SPA is served from here; in dev Vite handles it instead
if FRONTEND_BUILD.exists():
    app.mount("/_app", StaticFiles(directory=FRONTEND_BUILD / "_app"), name="assets")

    @app.get("/{path:path}", include_in_schema=False)
    def spa(path: str):
        if path.startswith("api/"):
            return JSONResponse({"error": "Not found"}, status_code=404)
        file = FRONTEND_BUILD / path
        if path and file.is_file():
            return FileResponse(file)
        # unknown paths get the SPA shell so client-side routing can take over
        return FileResponse(FRONTEND_BUILD / "200.html")
