"""A hand-made source so the pipeline runs end to end without the internet.

Three sellers of the same shirt: one great, one cheap but risky, one a likely
scam store. The mental models should pick the first and reject the third.
"""

from __future__ import annotations

from .models import Evidence, Offer, ProductRef, Signals


class DemoSource:
    name = "demo"

    async def research(self, product: ProductRef) -> list[Offer]:
        base = product.model_copy(update={"brand": "Northline"})
        return [
            Offer(
                product=base,
                seller="Northline (brand store)",
                price=68,
                shipping=0,
                delivery_days=4,
                return_cost=0,
                signals=Signals(
                    merchant_trust=0.92,
                    review_authenticity=0.85,
                    return_rate=0.12,
                    failure_rate_1y=0.03,
                    price_drop_probability=0.2,
                    expected_price_drop=10,
                ),
                evidence=[
                    Evidence(source="verified_review", claim="slim through the shoulders, relaxed waist"),
                    Evidence(source="reddit", claim="holds shape after 30+ washes"),
                    Evidence(source="outcomes", claim="88% of buyers kept it"),
                ],
            ),
            Offer(
                product=base,
                seller="MegaMart",
                price=59,
                shipping=6,
                delivery_days=9,
                return_cost=8,
                signals=Signals(
                    merchant_trust=0.78,
                    review_authenticity=0.7,
                    return_rate=0.35,
                    failure_rate_1y=0.05,
                ),
                evidence=[Evidence(source="verified_review", claim="sizing inconsistent between batches")],
            ),
            Offer(
                product=base,
                seller="best-deals-outlet.shop",
                price=24,
                shipping=0,
                delivery_days=21,
                return_cost=25,
                signals=Signals(merchant_trust=0.2, review_authenticity=0.3, return_rate=0.6),
                evidence=[Evidence(source="ad", claim="70% off today only")],
            ),
        ]
