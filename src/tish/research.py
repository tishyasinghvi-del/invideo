"""Stage [3]: ask every source in parallel, each with a deadline.

A source returns offers (with signals and evidence) for a product. Slow or
failing sources are dropped so one bad site never blocks the answer.
"""

from __future__ import annotations

import asyncio
import logging
from typing import Protocol

from .models import Offer, ProductRef

log = logging.getLogger(__name__)

DEFAULT_TIMEOUT_S = 15.0


class Source(Protocol):
    name: str

    async def research(self, product: ProductRef) -> list[Offer]: ...


async def _run(source: Source, product: ProductRef, timeout: float) -> list[Offer]:
    try:
        return await asyncio.wait_for(source.research(product), timeout)
    except asyncio.TimeoutError:
        log.warning("source %s timed out", source.name)
    except Exception:  # a broken source must not break the verdict
        log.exception("source %s failed", source.name)
    return []


async def fan_out(
    product: ProductRef, sources: list[Source], timeout: float = DEFAULT_TIMEOUT_S
) -> list[Offer]:
    results = await asyncio.gather(*(_run(s, product, timeout) for s in sources))
    return [offer for offers in results for offer in offers]
