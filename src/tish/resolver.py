"""Stage [1]: work out exactly which product the person means.

Skeleton version: names products from link slugs or the text itself.
To add: page fetch + structured data for links, a vision model + reverse image
search for photos and reels, and web search for vague descriptions.
"""

from __future__ import annotations

import re
from urllib.parse import urlparse

from .models import ProductRef, ShoppingRequest


def _slug_to_name(url: str) -> str:
    path = urlparse(url).path.strip("/").split("/")
    slug = max(path, key=len) if path else ""
    words = re.split(r"[-_]+", re.sub(r"\.\w+$", "", slug))
    return " ".join(w for w in words if w and not w.isdigit()).strip()


def canonical_id(name: str, brand: str | None = None) -> str:
    key = f"{brand or ''} {name}".lower()
    return re.sub(r"[^a-z0-9]+", "-", key).strip("-")


def resolve(request: ShoppingRequest) -> list[ProductRef]:
    """Return candidate products, most likely first. Empty means ask the user."""
    refs: list[ProductRef] = []
    for url in request.links:
        name = _slug_to_name(url) or urlparse(url).netloc
        refs.append(ProductRef(id=canonical_id(name), name=name, url=url, confidence=0.7))
    if not refs and request.text.strip():
        name = request.text.strip()
        refs.append(ProductRef(id=canonical_id(name), name=name, confidence=0.4))
    # TODO: images -> vision model + reverse image search.
    return refs
