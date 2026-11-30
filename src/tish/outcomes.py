"""Stage [7]: follow up after purchase and learn from what happened (mental model 12)."""

from __future__ import annotations

from datetime import date, timedelta

from .memory import MemoryStore
from .models import Offer, Outcome

FOLLOW_UPS = {
    "delivery": "Did it arrive on time and as described?",
    "day_30": "Still keeping it? Does it fit the way you hoped?",
    "day_90": "Still happy with it after three months?",
}


def schedule_follow_ups(offer: Offer, bought_on: date) -> list[tuple[date, str]]:
    delivery = bought_on + timedelta(days=offer.delivery_days or 5)
    return [
        (delivery + timedelta(days=1), FOLLOW_UPS["delivery"]),
        (bought_on + timedelta(days=30), FOLLOW_UPS["day_30"]),
        (bought_on + timedelta(days=90), FOLLOW_UPS["day_90"]),
    ]


class OutcomeLog:
    """In-memory outcome store. Later: the shared, anonymised outcome database."""

    def __init__(self, memory: MemoryStore) -> None:
        self._memory = memory
        self.outcomes: list[Outcome] = []

    def record(self, outcome: Outcome, brand: str | None = None) -> None:
        self.outcomes.append(outcome)
        user = self._memory.get(outcome.user_id)
        if outcome.product_id not in user.purchases:
            user.purchases.append(outcome.product_id)
        if brand and outcome.kept is False:
            user.returned_brands.add(brand.lower())
        if brand and outcome.still_happy_90d:
            user.liked_brands.add(brand.lower())
        self._memory.save(user)

    def return_rate(self, product_id: str) -> float | None:
        kept = [o.kept for o in self.outcomes if o.product_id == product_id and o.kept is not None]
        if not kept:
            return None
        return sum(1 for k in kept if not k) / len(kept)
