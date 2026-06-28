# Home Media Server — Backend

A FastAPI-based backend for streaming your local movie library.

## Quick Start

```bash
# Install dependencies into the existing venv
d:\.venv\Scripts\pip install -r requirements.txt

# Start the server
d:\.venv\Scripts\python main.py
# or
d:\.venv\Scripts\uvicorn main:app --host 0.0.0.0 --port 8000 --reload
```

Server runs at: http://localhost:8000  
Interactive API docs: http://localhost:8000/docs

## Configuration

Create a `.env` file in the `backend/` directory to override defaults:

```env
MOVIES_ROOT=D:\movies
HOST=0.0.0.0
PORT=8000
CACHE_TTL_SECONDS=600
```

## API Reference

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/health` | Health check |
| GET | `/api/catalog` | Hierarchical folder/movie tree |
| GET | `/api/catalog/flat` | Flat list of all movies |
| POST | `/api/catalog/refresh` | Force re-scan of movie directory |
| GET | `/api/stream/{file_path}` | Stream a video (Range request support) |

## Streaming

The `/api/stream/{file_path}` endpoint supports **HTTP Range requests** (RFC 7233).
This means browsers and media players can:
- Seek to any position in the video
- Pause and resume without restarting
- Buffer only what's needed

### Example

```bash
# Stream full file
curl http://localhost:8000/api/stream/Action/The%20Dark%20Knight.mkv

# Seek to byte range (what browsers do automatically)
curl -H "Range: bytes=0-1048575" http://localhost:8000/api/stream/Action/The%20Dark%20Knight.mkv
```

## Supported Formats

`.mp4`, `.mkv`, `.avi`, `.mov`, `.wmv`, `.m4v`, `.flv`, `.webm`, `.ts`, `.m2ts`
