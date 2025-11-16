"""Application settings and configuration helpers."""

from __future__ import annotations

import os
from functools import lru_cache

from pydantic import BaseModel, Field


class Settings(BaseModel):
    api_key: str = Field(
        default="local-dev-key",
        description="API key required in X-API-Key header",
    )


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    return Settings(api_key=os.getenv("API_KEY", "local-dev-key"))
