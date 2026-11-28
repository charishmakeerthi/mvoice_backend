"""Convenience script to run the GSSSB Voice Bot backend development server."""

import os
import sys
from pathlib import Path
import uvicorn

# Ensure the backend directory is in the Python path
BACKEND_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(BACKEND_DIR))

from app.core.config import settings

if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        try:
            sys.stdout.reconfigure(encoding="utf-8", errors="replace")
            sys.stderr.reconfigure(encoding="utf-8", errors="replace")
        except Exception:
            pass

    print("=" * 70)
    print(f">> Launching {settings.PROJECT_NAME} v{settings.VERSION}")
    print(f">> Server URL: http://{settings.HOST}:{settings.PORT}")
    print(f">> API Docs:   http://{settings.HOST}:{settings.PORT}/docs")
    print(f">> Health URL: http://{settings.HOST}:{settings.PORT}{settings.API_V1_STR}/health")
    print("=" * 70)

    uvicorn.run(
        "app.main:app",
        host=settings.HOST,
        port=settings.PORT,
        reload=settings.DEBUG,
        log_level="info",
    )
