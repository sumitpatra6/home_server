"""
Home Media Server — FastAPI application entry point.
"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles

from config import MOVIES_ROOT, HOST, PORT
from models import HealthResponse
from routers import catalog, stream, ui

# ── App setup ───────────────────────────────────────────────────────────────

app = FastAPI(
    title="Home Media Server",
    description=(
        "A Netflix-style home media server backend. "
        "Scans your local movie library, exposes a structured catalog, "
        "and streams video files with full Range request support."
    ),
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
)

# ── Static files ─────────────────────────────────────────────────────────────

app.mount("/static", StaticFiles(directory="static"), name="static")

# ── CORS — allow all origins so the UI (any port) can talk to the backend ──

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
    expose_headers=["Content-Range", "Accept-Ranges", "Content-Length"],
)

# ── Routers ─────────────────────────────────────────────────────────────────

# API routers first so /api/* is never shadowed by UI catch-all
app.include_router(catalog.router)
app.include_router(stream.router)

# Health endpoint
@app.get(
    "/api/health",
    response_model=HealthResponse,
    tags=["System"],
    summary="Health check",
    description="Returns the server status and whether the configured MOVIES_ROOT exists.",
)
def health() -> HealthResponse:
    return HealthResponse(
        status="ok",
        movies_root=str(MOVIES_ROOT),
        movies_root_exists=MOVIES_ROOT.exists(),
    )

# UI router (handles / and /play/*)
app.include_router(ui.router)

# ── Dev entrypoint ───────────────────────────────────────────────────────────

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host=HOST, port=PORT, reload=True)
