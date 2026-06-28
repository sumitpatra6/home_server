"""
Catalog router — exposes the movie tree and flat list.
"""
from fastapi import APIRouter
from cache import TTLCache
from models import CatalogResponse, FlatCatalogResponse, RefreshResponse
from scanner import build_catalog, build_flat_catalog

router = APIRouter(prefix="/api/catalog", tags=["Catalog"])

# Shared cache instances
_catalog_cache: TTLCache[CatalogResponse] = TTLCache()
_flat_cache: TTLCache[FlatCatalogResponse] = TTLCache()


@router.get(
    "",
    response_model=CatalogResponse,
    summary="Hierarchical movie catalog",
    description=(
        "Returns the complete folder/movie tree rooted at the configured MOVIES_ROOT. "
        "Results are cached (default 10 min) and refreshed automatically when the TTL expires."
    ),
)
def get_catalog() -> CatalogResponse:
    return _catalog_cache.get(build_catalog)


@router.get(
    "/flat",
    response_model=FlatCatalogResponse,
    summary="Flat movie list",
    description="Returns every movie as a flat list — useful for search and filtering in the UI.",
)
def get_flat_catalog() -> FlatCatalogResponse:
    return _flat_cache.get(build_flat_catalog)


@router.post(
    "/refresh",
    response_model=RefreshResponse,
    summary="Force re-scan",
    description="Invalidates the in-memory cache and triggers an immediate re-scan of MOVIES_ROOT.",
)
def refresh_catalog() -> RefreshResponse:
    _catalog_cache.invalidate()
    _flat_cache.invalidate()
    # Eagerly rebuild so the response already has the fresh count
    fresh = _catalog_cache.get(build_catalog)
    _flat_cache.get(build_flat_catalog)
    return RefreshResponse(
        message="Catalog refreshed successfully.",
        total_movies=fresh.total_movies,
    )
