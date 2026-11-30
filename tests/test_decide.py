import asyncio
from datetime import date, timedelta

from tish.decide import choose
from tish.demo import DemoSource
from tish.memory import MemoryStore, UserMemory
from tish.models import Constraints, Outcome, ProductRef, ShoppingRequest
from tish.outcomes import OutcomeLog
from tish.pipeline import run
from tish.scoring import wait_or_buy


def demo_offers():
    product = ProductRef(id="linen-shirt", name="linen shirt")
    return asyncio.run(DemoSource().research(product))


def test_trust_gate_rejects_scam_store():
    verdict = choose(demo_offers(), Constraints(budget=100), UserMemory(user_id="u"))
    assert any("best-deals-outlet.shop" in r for r in verdict.rejected)
    sellers = [verdict.pick.offer.seller] + [a.offer.seller for a in verdict.alternatives]
    assert "best-deals-outlet.shop" not in sellers


def test_pick_minimises_regret_not_price():
    verdict = choose(demo_offers(), Constraints(budget=100), UserMemory(user_id="u"))
    # MegaMart is cheaper on the sticker but riskier; the brand store should win.
    assert verdict.pick.offer.seller == "Northline (brand store)"
    assert verdict.alternatives and verdict.alternatives[0].offer.seller == "MegaMart"


def test_personal_history_raises_return_risk():
    fresh = choose(demo_offers(), Constraints(budget=100), UserMemory(user_id="u"))
    burned = choose(
        demo_offers(), Constraints(budget=100), UserMemory(user_id="u", returned_brands={"northline"})
    )
    assert burned.pick.expected_regret > fresh.pick.expected_regret
    assert burned.pick.total_cost >= fresh.pick.total_cost


def test_budget_filters_options():
    verdict = choose(demo_offers(), Constraints(budget=50), UserMemory(user_id="u"))
    assert verdict.pick is None


def test_wait_or_buy_respects_deadline():
    offer = demo_offers()[0]
    offer.signals.price_drop_probability = 0.9
    offer.signals.expected_price_drop = 30
    assert wait_or_buy(offer, Constraints()).startswith("wait")
    soon = Constraints(needed_by=date.today() + timedelta(days=5))
    assert wait_or_buy(offer, soon).startswith("buy now")


def test_pipeline_end_to_end():
    request = ShoppingRequest(user_id="u", text="linen shirt")
    verdict = asyncio.run(run(request, Constraints(budget=80), [DemoSource()], MemoryStore()))
    assert verdict.pick is not None
    assert "My pick" in verdict.message


def test_outcomes_update_memory():
    store = MemoryStore()
    log = OutcomeLog(store)
    log.record(Outcome(user_id="u", product_id="linen-shirt", seller="MegaMart", kept=False),
               brand="Northline")
    assert "northline" in store.get("u").returned_brands
    assert log.return_rate("linen-shirt") == 1.0
