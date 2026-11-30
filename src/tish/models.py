"""Core data shapes passed between pipeline stages."""

from __future__ import annotations

from datetime import date

from pydantic import BaseModel, Field


class ShoppingRequest(BaseModel):
    """What a person sent: any mix of text, links and images."""

    user_id: str
    text: str = ""
    links: list[str] = Field(default_factory=list)
    image_urls: list[str] = Field(default_factory=list)


class Constraints(BaseModel):
    """Mental model 1: intent becomes constraints."""

    must_have: list[str] = Field(default_factory=list)
    nice_to_have: list[str] = Field(default_factory=list)
    deal_breakers: list[str] = Field(default_factory=list)
    budget: float | None = None
    needed_by: date | None = None


class ProductRef(BaseModel):
    """A resolved product. `id` is canonical so research is shared across users."""

    id: str
    name: str
    brand: str | None = None
    url: str | None = None
    confidence: float = 1.0


class Evidence(BaseModel):
    """One sourced fact. Every claim in a verdict must trace back to one of these."""

    source: str  # e.g. "outcomes", "verified_review", "reddit", "brand"
    claim: str
    url: str | None = None


class Signals(BaseModel):
    """What research learned about an offer, beyond its listing."""

    merchant_trust: float = 0.5  # 0..1, from trust checks
    review_authenticity: float = 0.5  # 0..1, share of reviews judged genuine
    return_rate: float = 0.1  # 0..1, from outcomes or reviews
    failure_rate_1y: float = 0.05  # 0..1, breaks or wears out within a year
    price_drop_probability: float = 0.0  # 0..1, chance of a sale before the deadline
    expected_price_drop: float = 0.0  # currency units if a sale happens


class Offer(BaseModel):
    """A product sold by a specific seller at a specific price."""

    product: ProductRef
    seller: str
    price: float
    shipping: float = 0.0
    delivery_days: int | None = None
    return_cost: float = 0.0
    url: str | None = None
    signals: Signals = Field(default_factory=Signals)
    evidence: list[Evidence] = Field(default_factory=list)


class ScoredOption(BaseModel):
    offer: Offer
    total_cost: float
    expected_regret: float
    reasons: list[str] = Field(default_factory=list)


class Verdict(BaseModel):
    """Mental models 9 and 10: one pick, up to two alternatives, reasons, confidence."""

    pick: ScoredOption | None = None
    alternatives: list[ScoredOption] = Field(default_factory=list)
    rejected: list[str] = Field(default_factory=list)
    timing: str = "buy now"
    questions: list[str] = Field(default_factory=list)
    reasons: list[str] = Field(default_factory=list)
    confidence: float = 0.0
    message: str = ""


class Outcome(BaseModel):
    """Mental model 12: what actually happened after a purchase."""

    user_id: str
    product_id: str
    seller: str
    arrived_on_time: bool | None = None
    kept: bool | None = None
    still_happy_90d: bool | None = None
    note: str = ""
