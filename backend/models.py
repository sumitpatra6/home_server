"""
Pydantic models for API request/response schemas.
"""
from __future__ import annotations
from typing import Literal
from pydantic import BaseModel


class MovieItem(BaseModel):
    """Represents a single video file."""
    type: Literal["movie"] = "movie"
    name: str
    # Relative path from MOVIES_ROOT — safe to pass back to /api/stream
    path: str
    size_bytes: int
    extension: str
    modified_at: str  # ISO-8601
    # Computed by the UI layer — not persisted in the catalog cache
    hue: int = 0


class FolderItem(BaseModel):
    """Represents a directory node in the catalog tree."""
    type: Literal["folder"] = "folder"
    name: str
    # Relative path from MOVIES_ROOT
    path: str
    children: list[FolderItem | MovieItem]

    model_config = {"arbitrary_types_allowed": True}


class CatalogResponse(BaseModel):
    """Top-level catalog response."""
    root: str
    total_movies: int
    children: list[FolderItem | MovieItem]


class FlatMovieItem(BaseModel):
    """Flat representation of a movie for search/filter use cases."""
    name: str
    path: str
    folder: str
    size_bytes: int
    extension: str
    modified_at: str


class FlatCatalogResponse(BaseModel):
    root: str
    total_movies: int
    movies: list[FlatMovieItem]


class RefreshResponse(BaseModel):
    message: str
    total_movies: int


class HealthResponse(BaseModel):
    status: str
    movies_root: str
    movies_root_exists: bool


# Allow self-referencing model
FolderItem.model_rebuild()
