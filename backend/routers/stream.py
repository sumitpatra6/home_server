"""
Stream router — serves video files with full HTTP Range request support.
This allows browsers and media players to seek, pause, and resume playback.
"""
from __future__ import annotations

import os
from pathlib import Path
from typing import Generator

from fastapi import APIRouter, HTTPException, Request
from fastapi.responses import StreamingResponse, Response

from config import MOVIES_ROOT, VIDEO_EXTENSIONS, MIME_TYPES

router = APIRouter(prefix="/api/stream", tags=["Stream"])

# How many bytes to send per chunk during streaming
CHUNK_SIZE = 1024 * 1024  # 1 MB


def _resolve_safe_path(file_path: str) -> Path:
    """
    Resolve the requested path relative to MOVIES_ROOT.
    Raises 400 if path traversal is attempted, 404 if file not found,
    403 if the extension is not a supported video format.
    """
    # Normalise and resolve to an absolute path
    requested = (MOVIES_ROOT / file_path).resolve()

    # Guard against path traversal (e.g. ../../etc/passwd)
    try:
        requested.relative_to(MOVIES_ROOT.resolve())
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid file path.")

    if not requested.exists() or not requested.is_file():
        raise HTTPException(status_code=404, detail=f"File not found: {file_path}")

    if requested.suffix.lower() not in VIDEO_EXTENSIONS:
        raise HTTPException(
            status_code=403,
            detail=f"Extension '{requested.suffix}' is not a supported video format.",
        )

    return requested


def _file_chunk_generator(path: Path, start: int, end: int) -> Generator[bytes, None, None]:
    """Yield file bytes in CHUNK_SIZE pieces from start to end (inclusive)."""
    with open(path, "rb") as f:
        f.seek(start)
        remaining = end - start + 1
        while remaining > 0:
            read_size = min(CHUNK_SIZE, remaining)
            data = f.read(read_size)
            if not data:
                break
            yield data
            remaining -= len(data)


@router.get(
    "/{file_path:path}",
    summary="Stream a video file",
    description=(
        "Streams the video at the given relative path under MOVIES_ROOT. "
        "Supports HTTP Range requests (RFC 7233) so clients can seek freely. "
        "Returns 206 Partial Content for range requests, 200 for full file requests."
    ),
    responses={
        200: {"description": "Full file response"},
        206: {"description": "Partial content (range request)"},
        400: {"description": "Invalid / traversal path"},
        403: {"description": "Unsupported file extension"},
        404: {"description": "File not found"},
        416: {"description": "Range not satisfiable"},
    },
)
async def stream_video(file_path: str, request: Request) -> Response:
    resolved = _resolve_safe_path(file_path)
    file_size = resolved.stat().st_size
    mime_type = MIME_TYPES.get(resolved.suffix.lower(), "application/octet-stream")

    range_header = request.headers.get("Range")

    if range_header is None:
        # ── No Range header → send the full file ────────────────────────────
        headers = {
            "Content-Length": str(file_size),
            "Accept-Ranges": "bytes",
            "Content-Type": mime_type,
        }
        return StreamingResponse(
            _file_chunk_generator(resolved, 0, file_size - 1),
            status_code=200,
            headers=headers,
            media_type=mime_type,
        )

    # ── Parse Range header (e.g. "bytes=0-1023") ────────────────────────────
    try:
        range_value = range_header.strip().replace("bytes=", "")
        range_start_str, range_end_str = range_value.split("-")
        start = int(range_start_str) if range_start_str else 0
        end = int(range_end_str) if range_end_str else file_size - 1
    except (ValueError, AttributeError):
        raise HTTPException(status_code=416, detail="Invalid Range header.")

    # Clamp end to file size
    end = min(end, file_size - 1)

    if start > end or start < 0:
        raise HTTPException(
            status_code=416,
            detail=f"Range not satisfiable: {range_header} (file size: {file_size})",
        )

    content_length = end - start + 1

    headers = {
        "Content-Range": f"bytes {start}-{end}/{file_size}",
        "Content-Length": str(content_length),
        "Accept-Ranges": "bytes",
        "Content-Type": mime_type,
    }

    return StreamingResponse(
        _file_chunk_generator(resolved, start, end),
        status_code=206,
        headers=headers,
        media_type=mime_type,
    )
