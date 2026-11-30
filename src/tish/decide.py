"""Stage [5]: turn researched offers into one verdict, using the mental models."""

from __future__ import annotations

from .memory import UserMemory
from .models import Constraints, Offer, ScoredOption, Verdict
from .scoring import (
    evidence_strength,
    expected_regret,
    passes_trust_gate,
    personal_return_risk,
    total_cost,
    wait_or_buy,
)


def clarifying_questions(constraints: Constraints, memory: UserMemory) -> list[str]:
    """Mental model 2: ask at most 3 questions, only ones that change the pick."""
    questions = []
    if constraints.budget is None and memory.budget_hint is None:
        questions.append("What's your budget?")
    if not constraints.must_have:
        questions.append("What must it absolutely have?")
    return questions[:3]


def _score(offer: Offer, memory: UserMemory) -> ScoredOption:
    risk = personal_return_risk(offer, memory)
    cost = total_cost(offer, risk)
    regret = expected_regret(offer, risk)
    reasons = [
        f"total cost about {cost:.0f} including shipping and return risk",
        f"return risk for you about {risk:.0%}",
    ]
    if offer.delivery_days is not None:
        reasons.append(f"arrives in about {offer.delivery_days} days")
    reasons += [f"{e.source}: {e.claim}" for e in offer.evidence[:3]]
    return ScoredOption(offer=offer, total_cost=cost, expected_regret=regret, reasons=reasons)


def choose(offers: list[Offer], constraints: Constraints, memory: UserMemory) -> Verdict:
    """Mental models 3-11. Ranking never reads commercial fields (model 11)."""
    verdict = Verdict(questions=clarifying_questions(constraints, memory))
    budget = constraints.budget or memory.budget_hint

    eligible: list[ScoredOption] = []
    for offer in offers:
        ok, why = passes_trust_gate(offer)
        if not ok:
            verdict.rejected.append(why)
            continue
        option = _score(offer, memory)
        if budget is not None and option.total_cost > budget:
            verdict.rejected.append(f"{offer.seller}: over budget ({option.total_cost:.0f})")
            continue
        eligible.append(option)

    if not eligible:
        verdict.reasons.append("No option passed the trust and budget checks.")
        return verdict

    # Model 6: least regret first; total cost breaks ties.
    eligible.sort(key=lambda o: (o.expected_regret, o.total_cost))
    verdict.pick = eligible[0]

    # Model 9: alternatives must win on a different axis.
    rest = eligible[1:]
    cheapest = min(rest, key=lambda o: o.total_cost, default=None)
    if cheapest and cheapest.total_cost < verdict.pick.total_cost:
        verdict.alternatives.append(cheapest)
    safest_other = next((o for o in rest if o not in verdict.alternatives), None)
    if safest_other:
        verdict.alternatives.append(safest_other)

    verdict.timing = wait_or_buy(verdict.pick.offer, constraints)
    verdict.reasons = verdict.pick.reasons
    # Model 10: confidence reflects how much independent evidence exists.
    verdict.confidence = round(0.4 + 0.6 * evidence_strength(verdict.pick.offer), 2)
    return verdict
