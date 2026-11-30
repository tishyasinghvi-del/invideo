"""Stage [6]: turn a verdict into the message the person reads.

The ranking itself is deterministic (decide.py). Claude only writes the
explanation, so a model can never quietly change which product wins.
"""

from __future__ import annotations

import json

from .models import Verdict

SYSTEM = (
    "You are a smart, honest friend helping someone buy the right thing. "
    "Write a short WhatsApp-style message (under 120 words) from the verdict JSON: "
    "the pick and why, the alternatives and what each is better at, anything rejected "
    "and why, and whether to buy now or wait. Only use facts in the JSON. "
    "If confidence is below 0.6, say the evidence is thin."
)


def template_message(verdict: Verdict) -> str:
    if verdict.pick is None:
        lines = ["I couldn't find an option I'd trust within your limits."]
        lines += [f"- {r}" for r in verdict.rejected]
        return "\n".join(lines)
    p = verdict.pick.offer
    lines = [f"My pick: {p.product.name} from {p.seller} at {p.price:.0f}."]
    lines += [f"- {r}" for r in verdict.reasons]
    for alt in verdict.alternatives:
        lines.append(f"Also consider: {alt.offer.product.name} from {alt.offer.seller} "
                     f"(total about {alt.total_cost:.0f})")
    for r in verdict.rejected:
        lines.append(f"Skipped: {r}")
    lines.append(f"Timing: {verdict.timing}. Confidence: {verdict.confidence:.0%}.")
    if verdict.questions:
        lines.append("To sharpen this: " + " ".join(verdict.questions))
    return "\n".join(lines)


def claude_message(verdict: Verdict) -> str:
    """Ask Claude to write the message. Falls back to the template on any refusal."""
    import anthropic

    client = anthropic.Anthropic()
    response = client.beta.messages.create(
        model="claude-opus-5-5",
        max_tokens=2000,
        system=SYSTEM,
        messages=[{"role": "user", "content": json.dumps(verdict.model_dump(mode="json"))}],
        output_config={"effort": "low"},
        betas=["server-side-fallback-2026-07-01"],
        fallbacks="default",
    )
    if response.stop_reason == "refusal":
        return template_message(verdict)
    text = "".join(b.text for b in response.content if b.type == "text").strip()
    return text or template_message(verdict)
