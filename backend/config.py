"""
Application configuration loaded from environment variables / .env file.
"""
from pathlib import Path
from dotenv import load_dotenv
import os

load_dotenv()

# Root directory where movies are stored
MOVIES_ROOT: Path = Path(os.getenv("MOVIES_ROOT", r"D:\movies"))

# Server settings
HOST: str = os.getenv("HOST", "0.0.0.0")
PORT: int = int(os.getenv("PORT", "8000"))

# Catalog cache TTL in seconds (default: 10 minutes)
CACHE_TTL_SECONDS: int = int(os.getenv("CACHE_TTL_SECONDS", "600"))

# Supported video file extensions
VIDEO_EXTENSIONS: frozenset[str] = frozenset({
    ".mp4", ".mkv", ".avi", ".mov", ".wmv",
    ".m4v", ".flv", ".webm", ".ts", ".m2ts",
})

# MIME type map for streaming
MIME_TYPES: dict[str, str] = {
    ".mp4":  "video/mp4",
    ".mkv":  "video/x-matroska",
    ".avi":  "video/x-msvideo",
    ".mov":  "video/quicktime",
    ".wmv":  "video/x-ms-wmv",
    ".m4v":  "video/x-m4v",
    ".flv":  "video/x-flv",
    ".webm": "video/webm",
    ".ts":   "video/mp2t",
    ".m2ts": "video/mp2t",
}
