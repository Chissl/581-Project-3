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

from fastapi import FastAPI
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from app.api import health
from app.data import db

FRONTEND_BUILD = Path(__file__).resolve().parents[2] / "frontend" / "build"


@asynccontextmanager
async def lifespan(app: FastAPI):
    db.pool.open()
    db.init_schema()
    yield
    db.pool.close()


app = FastAPI(title="Roommate Manager", lifespan=lifespan)
app.include_router(health.router, prefix="/api")

# in production the built SPA is served from here; in dev Vite handles it instead
if FRONTEND_BUILD.exists():
    app.mount("/_app", StaticFiles(directory=FRONTEND_BUILD / "_app"), name="assets")

    @app.get("/{path:path}", include_in_schema=False)
    def spa(path: str):
        file = FRONTEND_BUILD / path
        if path and file.is_file():
            return FileResponse(file)
        # unknown paths get the SPA shell so client-side routing can take over
        return FileResponse(FRONTEND_BUILD / "200.html")
