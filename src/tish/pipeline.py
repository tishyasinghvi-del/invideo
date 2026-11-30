"""The whole flow, stage [1] to [6]: request in, verdict out."""

from __future__ import annotations

from .decide import choose
from .explain import claude_message, template_message
from .memory import MemoryStore
from .models import Constraints, ShoppingRequest, Verdict
from .research import Source, fan_out
from .resolver import resolve


async def run(
    request: ShoppingRequest,
    constraints: Constraints,
    sources: list[Source],
    memory: MemoryStore,
    use_claude: bool = False,
) -> Verdict:
    products = resolve(request)
    if not products:
        return Verdict(questions=["What are you looking for? A link, photo or description works."])

    offers = []
    for product in products[:3]:
        offers += await fan_out(product, sources)

    verdict = choose(offers, constraints, memory.get(request.user_id))
    verdict.message = claude_message(verdict) if use_claude else template_message(verdict)
    return verdict
