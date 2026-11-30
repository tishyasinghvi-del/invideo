# Mental models

How the agent thinks when it decides what someone should buy, and how we think about the company. Each agent model names the code that applies it, so the docs and the behaviour can't drift apart.

## How the agent decides

### 1. Intent becomes constraints

Every request is turned into four lists before any searching: **must-haves**, **nice-to-haves**, **deal-breakers**, plus **budget** and **needed-by date**. "Slim on the shoulders, loose at the waist, under $80" becomes must-haves `[slim shoulders, relaxed waist]` and budget `80`.
Code: `Constraints` in `src/tish/models.py`.

### 2. Ask only what changes the answer

Ask at most 3 clarifying questions, and only ones whose answer would change the pick (usually budget, size, or deadline). Never ask what memory already knows.
Code: `clarifying_questions()` in `src/tish/decide.py`.

### 3. Trust before value

A cheap option from an untrustworthy seller is not cheap. Sellers below the trust threshold, or products whose reviews look fake, are removed **before** price is considered.
Code: `passes_trust_gate()` in `src/tish/scoring.py`.

### 4. Evidence outranks claims

Sources are weighted by independence: post-purchase outcomes > verified-purchase reviews > independent long-form (Reddit threads, YouTube teardowns) > brand claims > ads. A brand saying "true to size" counts for less than 40 buyers saying it runs small.
Code: `SOURCE_WEIGHT` in `src/tish/scoring.py`.

### 5. Total cost, not price

What you actually pay = price + shipping + (chance of returning it × what a return costs you). A $60 shirt with a 40% return rate and $8 return shipping costs more than it looks.
Code: `total_cost()` in `src/tish/scoring.py`.

### 6. Minimise regret, not maximise features

Rank by expected regret: the chance it goes wrong (return, failure within a year) times what that costs. The best pick is the one least likely to disappoint *this* person.
Code: `expected_regret()` in `src/tish/scoring.py`.

### 7. Personal history beats averages

If this person returned a brand before, or a size ran small for them, that outweighs population data. Memory adjusts the return risk for each option.
Code: `personal_return_risk()` in `src/tish/scoring.py`.

### 8. Buy now or wait

Wait only if the expected saving (chance of a price drop × size of the drop) is meaningful **and** the deadline allows. Otherwise buy now.
Code: `wait_or_buy()` in `src/tish/scoring.py`.

### 9. One pick, two alternatives on different axes

Never a list of ten. One recommendation, plus up to two alternatives that each win on something different (cheapest, lowest risk).
Code: `choose()` in `src/tish/decide.py`.

### 10. Show the reasons and the uncertainty

Every verdict says why, cites where the evidence came from, and states its confidence. When evidence is thin, say so instead of guessing.
Code: `Verdict.reasons` and `Verdict.confidence` in `src/tish/models.py`.

### 11. Neutral by design

No seller can pay to change a ranking. Affiliate links are disclosed and never change which product is picked.
Code: ranking in `src/tish/decide.py` reads no commercial fields.

### 12. Close the loop

Every purchase gets follow-ups: at delivery, at 30 days, at 90 days. What happened (on time? kept? broke?) updates personal memory and the shared outcome data. This loop is the moat.
Code: `src/tish/outcomes.py`.

## How we think about the company

1. **The 10x test.** If models became 10x better and free tomorrow, would we get stronger or die? Outcome data and trust signals get stronger; a thin wrapper dies.
2. **Neutrality is the moat.** Meta sees Muse, Google sees Gemini, Amazon sees Amazon. A neutral layer across all of them is worth more than any one slice.
3. **Ground truth can't be generated.** Better reasoning is free; knowing that a sofa arrived 3 weeks late is not.
4. **Sell to and through agents.** Live inside the agents people already use instead of competing with them.
5. **Evidence over opinion.** Customer conversations, usage and revenue count. Research and our own excitement don't.
