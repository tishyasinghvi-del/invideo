# Architecture

A shopping agent that takes anything a person sends (a link, a photo, a reel, a vague description), works out the exact product, researches it across sources, checks what's real, and returns one clear verdict. After the purchase it follows up, and those outcomes make every later answer better.

## The map

```
USER ── WhatsApp · iMessage/SMS · inside ChatGPT/Claude (MCP)
  │   sends: link · photo · reel · voice note · "that pink lip thing"
  ▼
[0] CHANNELS ──────── webhook / connector, user identity, rate limits, shopping-only guardrail
  ▼
[1] RESOLVER ──────── what exactly is this? → canonical product id (asks "did you mean X?" if unsure)
  ▼
[2] PRODUCT GRAPH ─── cache of products, sellers, prices, reviews, outcomes
  │       fresh hit → skip to [5]          miss or stale ↓
[3] RESEARCH FAN-OUT ─ all sources in parallel, each with a deadline
  │       marketplaces · brand site · Reddit · review sites · price history
  │       return policy · delivery times · merchant trust · real customer photos
  ▼
[4] EXTRACT ───────── raw pages → structured offers, signals and evidence (each keeps its source)
  ▼
[5] DECIDE ────────── mental models: trust gate → total cost → regret → personal history
  │                   → one pick + two alternatives + buy-now-or-wait + reasons + confidence
  ▼
[6] REPLY ─────────── quick first answer, then the full verdict
  ▼
[7] OUTCOME LOOP ──── follow-ups at delivery / 30 / 90 days → memory + outcome data → [2]  ◄ the moat

Alongside: USER MEMORY (sizes, past purchases, returns, taste; the user owns it)
```

## Where each part lives

| Stage | Code | Status |
|---|---|---|
| [0] Channels | `src/tish/channels/` | Stub: WhatsApp webhook outline |
| [1] Resolver | `src/tish/resolver.py` | Stub: names products from links and text; vision and search to add |
| [2] Product graph | — | Not started: Postgres + vector search |
| [3] Research fan-out | `src/tish/research.py` | Working: parallel sources with deadlines; demo source only |
| [4] Extract | — | Not started: model-based extraction into `Offer` / `Evidence` |
| [5] Decide | `src/tish/scoring.py`, `src/tish/decide.py` | Working: mental models applied in code; optional Claude-written verdict |
| [6] Reply | `src/tish/cli.py` | Demo only: prints the verdict |
| [7] Outcome loop | `src/tish/outcomes.py` | Working in memory: follow-up schedule and outcome recording |
| User memory | `src/tish/memory.py` | Working in memory; JSON file persistence |

## Build order

1. **Decide** on hand-made data (done in the skeleton). Prove the mental models produce picks a person agrees with.
2. **Resolver** for links from 3 big retailers, then photos.
3. **One real research source** per kind: a marketplace, a review source, price history.
4. **Channel:** a Claude connector (MCP) first, because the people we interviewed already decide inside Claude and ChatGPT. WhatsApp and SMS after.
5. **Outcome loop** with real follow-up messages.
6. **Product graph** once repeat questions make caching worth it.

## Rules that shape the build

- Licensed APIs and data first; scraping only where allowed. Amazon prohibits scraping and Reddit's API is paid.
- Every fact keeps its source, so every verdict can show its evidence.
- Ranking never reads commercial fields (affiliate rates, sponsorship).
