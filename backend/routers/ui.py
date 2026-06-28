"""
UI router — server-side rendered pages (browse & player).
"""
from __future__ import annotations

import hashlib
import socket
from pathlib import Path
from urllib.parse import quote, unquote

from fastapi import APIRouter, HTTPException, Request
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates

from cache import TTLCache
from config import MOVIES_ROOT, PORT, VIDEO_EXTENSIONS
from models import CatalogResponse, FolderItem, MovieItem
from scanner import build_catalog

router = APIRouter(tags=["UI"])

# Use the same cache as the catalog API router
_catalog_cache: TTLCache[CatalogResponse] = TTLCache()

# Templates directory relative to the working directory (backend/)
templates = Jinja2Templates(directory="templates")

# ── Jinja2 filters ───────────────────────────────────────────────

def _urlencode_filter(value: str) -> str:
    """URL-encode a file path, preserving forward slashes as %2F."""
    return quote(str(value), safe="")


def _hue_filter(name: str) -> int:
    """Deterministic hue 0-359 from a string — consistent across page loads."""
    digest = hashlib.md5(name.encode()).hexdigest()
    return int(digest[:6], 16) % 360


templates.env.filters["urlencode"] = _urlencode_filter
templates.env.filters["hue"] = _hue_filter


def _get_local_ip() -> str:
    """Return the machine's LAN IP address (best-effort)."""
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("8.8.8.8", 80))
        ip = s.getsockname()[0]
        s.close()
        return ip
    except Exception:
        return "127.0.0.1"


# ── Helpers ──────────────────────────────────────────────────────

def _inject_hues(items: list) -> list:
    """
    Walk the catalog tree and return a new list with .hue set on every MovieItem.
    Uses model_copy so the cached originals are never mutated.
    """
    result = []
    for item in items:
        if isinstance(item, MovieItem):
            result.append(item.model_copy(update={"hue": _hue_filter(item.name)}))
        elif isinstance(item, FolderItem):
            result.append(item.model_copy(update={"children": _inject_hues(item.children)}))
        else:
            result.append(item)
    return result


def _resolve_movie_path(file_path: str) -> Path:
    """Validate and resolve a relative path under MOVIES_ROOT."""
    decoded = unquote(file_path)
    resolved = (MOVIES_ROOT / decoded).resolve()
    try:
        resolved.relative_to(MOVIES_ROOT.resolve())
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid path.")
    if not resolved.exists():
        raise HTTPException(status_code=404, detail="File not found.")
    return resolved


# ── Routes ───────────────────────────────────────────────────────

@router.get("/", response_class=HTMLResponse, include_in_schema=False)
def browse(request: Request) -> HTMLResponse:
    """Home page — hierarchical media browser."""
    catalog = _catalog_cache.get(build_catalog)
    hued_catalog = catalog.model_copy(update={"children": _inject_hues(catalog.children)})
    return templates.TemplateResponse(
        "browse.html",
        {
            "request": request,
            "catalog": hued_catalog,
            "server_ip": _get_local_ip(),
            "server_port": PORT,
        },
    )


@router.get("/play/{file_path:path}", response_class=HTMLResponse, include_in_schema=False)
def play(request: Request, file_path: str) -> HTMLResponse:
    """Player page — full-screen video player for the given file."""
    resolved = _resolve_movie_path(file_path)

    if resolved.suffix.lower() not in VIDEO_EXTENSIONS:
        raise HTTPException(status_code=403, detail="Not a supported video file.")

    movie_name = resolved.stem
    extension = resolved.suffix.lstrip(".").lower()

    return templates.TemplateResponse(
        "player.html",
        {
            "request": request,
            "file_path": file_path,
            "movie_name": movie_name,
            "extension": extension,
        },
    )
