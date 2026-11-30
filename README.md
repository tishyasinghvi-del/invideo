# Tish

A shopping agent that takes anything you send (a link, a photo, a description), researches it, checks what's real, and gives you one clear verdict: what to buy, two alternatives, what it rejected and why, and whether to buy now or wait. After you buy, it follows up, and what happened makes every later answer better.

- How it's built: [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md)
- How it decides: [docs/MENTAL_MODELS.md](docs/MENTAL_MODELS.md)

## Layout

```
src/tish/
  models.py      data shapes: request, constraints, offer, signals, verdict, outcome
  resolver.py    [1] what exact product is this?
  research.py    [3] ask every source in parallel, each with a deadline
  scoring.py     the mental models as functions: trust gate, total cost, regret, timing
  decide.py      [5] one pick + two alternatives, with reasons and confidence
  explain.py     [6] the message the person reads (template, or written by Claude)
  outcomes.py    [7] follow-ups after purchase and learning from them
  memory.py      per-user sizes, taste, returns
  pipeline.py    the whole flow, request in, verdict out
  demo.py        a hand-made source so everything runs offline
  channels/      [0] WhatsApp and other entry points (outline)
tests/           checks that the mental models behave
```

## Run it

```bash
pip install -e ".[dev]"
pytest
python -m tish.cli "linen shirt, slim shoulders, loose waist" --budget 80
python -m tish.cli "linen shirt" --budget 80 --claude   # needs ANTHROPIC_API_KEY
```

The demo has three sellers of one shirt. The agent picks the brand store, offers the cheaper but riskier marketplace as an alternative, and rejects the scam-looking store before price is even considered.
