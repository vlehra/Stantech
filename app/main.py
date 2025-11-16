"""Application entrypoint."""

from __future__ import annotations

from fastapi import FastAPI

from .routers import items

app = FastAPI(title="Book Catalog API", version="0.1.0")
app.include_router(items.router)


@app.get("/health", tags=["health"])
def health_check():
    """Basic liveliness probe."""
    return {"status": "ok"}
