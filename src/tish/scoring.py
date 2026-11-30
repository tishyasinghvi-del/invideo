"""The agent's mental models as plain functions. See docs/MENTAL_MODELS.md."""

from __future__ import annotations

from datetime import date

from .memory import UserMemory
from .models import Constraints, Offer

TRUST_THRESHOLD = 0.6
AUTHENTICITY_THRESHOLD = 0.5
RETURN_HASSLE = 10.0  # the cost of a return beyond shipping: time and effort
MIN_WORTHWHILE_SAVING = 5.0

# Mental model 4: independent evidence outranks claims.
SOURCE_WEIGHT = {
    "outcomes": 1.0,
    "verified_review": 0.8,
    "reddit": 0.6,
    "video_review": 0.6,
    "brand": 0.3,
    "ad": 0.1,
}


def passes_trust_gate(offer: Offer) -> tuple[bool, str]:
    """Mental model 3: trust before value."""
    s = offer.signals
    if s.merchant_trust < TRUST_THRESHOLD:
        return False, f"{offer.seller}: seller trust too low ({s.merchant_trust:.0%})"
    if s.review_authenticity < AUTHENTICITY_THRESHOLD:
        return False, f"{offer.seller}: reviews look unreliable ({s.review_authenticity:.0%} genuine)"
    return True, ""


def personal_return_risk(offer: Offer, memory: UserMemory) -> float:
    """Mental model 7: personal history beats averages."""
    risk = offer.signals.return_rate
    brand = (offer.product.brand or "").lower()
    if brand and brand in memory.returned_brands:
        risk = min(1.0, risk + 0.3)
    if brand and brand in memory.liked_brands:
        risk = max(0.0, risk - 0.1)
    return risk


def total_cost(offer: Offer, return_risk: float) -> float:
    """Mental model 5: total cost, not price."""
    return offer.price + offer.shipping + return_risk * offer.return_cost


def expected_regret(offer: Offer, return_risk: float) -> float:
    """Mental model 6: chance it goes wrong times what that costs."""
    s = offer.signals
    return return_risk * (offer.return_cost + RETURN_HASSLE) + s.failure_rate_1y * offer.price


def evidence_strength(offer: Offer) -> float:
    """Mental model 4: how much independent evidence backs this offer (0..1)."""
    if not offer.evidence:
        return 0.0
    weights = [SOURCE_WEIGHT.get(e.source, 0.2) for e in offer.evidence]
    return min(1.0, sum(weights) / 3)


def wait_or_buy(offer: Offer, constraints: Constraints, today: date | None = None) -> str:
    """Mental model 8: wait only if the expected saving is real and the deadline allows."""
    s = offer.signals
    saving = s.price_drop_probability * s.expected_price_drop
    if saving < MIN_WORTHWHILE_SAVING:
        return "buy now"
    if constraints.needed_by is not None:
        days_left = (constraints.needed_by - (today or date.today())).days
        if offer.delivery_days is not None and days_left <= offer.delivery_days + 7:
            return "buy now: no time to wait for a sale"
    return f"wait: about {saving:.0f} expected saving if you hold off"
