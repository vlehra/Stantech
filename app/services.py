"""Business logic helpers."""

from __future__ import annotations


def generate_catalog_code(sequence_value: int) -> str:
    """Return a stable catalog code for a book."""
    if sequence_value < 0:
        raise ValueError("sequence_value must be non-negative")
    return f"BK-{sequence_value:05d}"
