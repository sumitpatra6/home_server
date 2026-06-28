"""
Recursive directory scanner that builds a hierarchical movie catalog.
"""
from __future__ import annotations
from pathlib import Path
from datetime import datetime, timezone

from config import MOVIES_ROOT, VIDEO_EXTENSIONS
from models import CatalogResponse, FlatCatalogResponse, FlatMovieItem, FolderItem, MovieItem


def _scan_directory(directory: Path, root: Path) -> tuple[list[FolderItem | MovieItem], int]:
    """
    Recursively scan a directory and return a list of FolderItem/MovieItem nodes
    and the total count of movies found.
    """
    children: list[FolderItem | MovieItem] = []
    total_movies = 0

    try:
        entries = sorted(directory.iterdir(), key=lambda e: (e.is_file(), e.name.lower()))
    except PermissionError:
        return [], 0

    for entry in entries:
        if entry.name.startswith("."):
            # Skip hidden files and directories
            continue

        relative = entry.relative_to(root).as_posix()

        if entry.is_dir():
            sub_children, sub_count = _scan_directory(entry, root)
            if sub_count > 0:
                # Only include folders that contain at least one movie
                children.append(
                    FolderItem(
                        name=entry.name,
                        path=relative,
                        children=sub_children,
                    )
                )
                total_movies += sub_count

        elif entry.is_file() and entry.suffix.lower() in VIDEO_EXTENSIONS:
            stat = entry.stat()
            modified_at = datetime.fromtimestamp(stat.st_mtime, tz=timezone.utc).isoformat()
            children.append(
                MovieItem(
                    name=entry.stem,
                    path=relative,
                    size_bytes=stat.st_size,
                    extension=entry.suffix.lstrip(".").lower(),
                    modified_at=modified_at,
                )
            )
            total_movies += 1

    return children, total_movies


def build_catalog() -> CatalogResponse:
    """Scan MOVIES_ROOT and return the full hierarchical catalog."""
    children, total_movies = _scan_directory(MOVIES_ROOT, MOVIES_ROOT)
    return CatalogResponse(
        root=str(MOVIES_ROOT),
        total_movies=total_movies,
        children=children,
    )


def build_flat_catalog() -> FlatCatalogResponse:
    """Scan MOVIES_ROOT and return a flat list of all movies."""
    movies: list[FlatMovieItem] = []
    _flatten(MOVIES_ROOT, MOVIES_ROOT, movies)
    return FlatCatalogResponse(
        root=str(MOVIES_ROOT),
        total_movies=len(movies),
        movies=movies,
    )


def _flatten(directory: Path, root: Path, acc: list[FlatMovieItem]) -> None:
    """Recursively collect all video files into a flat list."""
    try:
        entries = sorted(directory.iterdir(), key=lambda e: e.name.lower())
    except PermissionError:
        return

    for entry in entries:
        if entry.name.startswith("."):
            continue
        if entry.is_dir():
            _flatten(entry, root, acc)
        elif entry.is_file() and entry.suffix.lower() in VIDEO_EXTENSIONS:
            stat = entry.stat()
            modified_at = datetime.fromtimestamp(stat.st_mtime, tz=timezone.utc).isoformat()
            relative = entry.relative_to(root).as_posix()
            acc.append(
                FlatMovieItem(
                    name=entry.stem,
                    path=relative,
                    folder=entry.parent.relative_to(root).as_posix(),
                    size_bytes=stat.st_size,
                    extension=entry.suffix.lstrip(".").lower(),
                    modified_at=modified_at,
                )
            )
