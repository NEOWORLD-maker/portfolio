---
name: "calibrated-forecast"
description: "Use it to estimate something uncertain with honest numbers instead of gut feeling: 'how likely is this to work?', 'how long will it really take', 'how much can we sell', 'give me a ballpark', 'quick market size', 'does this data point change anything?'. Starts from the base rate, gives ranges, updates with each piece of evidence and bounds what can't be measured by breaking it down. Don't use it if the figure can be looked up or measured: go and find it."
metadata:
  author: "NEOWORLD-maker"
---

# Calibrated forecast

> Author: **NEOWORLD-maker** ([GitHub](https://github.com/NEOWORLD-maker))

Goal: replace "probably", "it'll be fine" and invented round numbers with estimates that carry a range, a source and the signal that would prove them wrong. A calibrated forecast lands inside its 80% interval about 8 times out of 10.

## Modes
- **Quick**: claim + base rate + 80% range + what would disprove it.
- **Full**: all 6 steps with a table of updates.

## 1. Testable claim
Outcome + deadline + unit. Bad: "the launch will go well". Good: "≥ 400 paying customers by June 30".

## 2. Base rate first (outside view)
- What group of similar cases is this an example of? (software projects of this size, launches in the industry, hires with this profile).
- How often did those turn out the way we hope? That is the starting probability.
- Adjust from there only with a written reason why this case is different, and name an alternative reference class with its own rate.
- If there is no real reference group, say so: it is a **guess**, not a calibrated forecast.
Useful pointers when you have no data of your own: large projects run late and over budget far more often than planned; optimism within the team itself is the norm, so widen the range.

## 3. A range, not a point
Give 50% and 80% intervals. Assume overconfidence and widen them if the outside view is thin. Never be more precise than the data allows (no "37.4%" on top of a guess).

## 4. Update with evidence
When new data arrives, ask: how much more likely are we to see this if the hypothesis is true than if it is false?
- Probability → odds: p / (1 − p). Multiply by that ratio. Convert back: odds / (1 + odds).
- Rough strength of the ratio: 1.5-3× weak · 3-10× moderate · 10-100× strong · >100× decisive. A ratio close to 1 is noise, however striking it looks.
- Example: base rate 20% (odds 0.25). A positive pilot is 4 times more likely if the product works → 0.25 × 4 = 1 → 50%.
- With rare events, even a striking signal usually still leaves most of the probability on a false alarm.

## 5. Bound what can't be measured (decomposition)
Quantity = factor 1 × factor 2 × … Give each factor a range, multiply, and report "about X, give or take a factor of 3-5". Ask: would the decision change if I were off by a factor of 10? If a factor can be looked up, look it up.

## 6. What it means for the decision
What you would do if the real value lands at the low end, and what if it lands at the high end. If the decision is the same across the whole range, stop estimating and act. If not, name the cheapest piece of data that would narrow the range.

## Response format
1. **Claim**. 2. **Base rate** and adjustment. 3. **50% / 80% range**. 4. **Updates** (table: evidence, ratio, before → after). 5. **Decomposition**, if used. 6. **Implication** and the signal that would disprove it.

## Rules
- Never dress up a figure you could look up as a probability: look it up.
- Never make up base rates or sources; if it is a rough recollection, say so.
- Always separate what is known from what is assumed.

## Before delivering
- [ ] There is a base rate or the label "guess".
- [ ] There is a range and a disproving signal.
- [ ] It says whether the decision changes within the range.

## Connections
Feeds `decision-memo`, `business-viability-analyst` and `project-pre-mortem` with honest estimates.

## Tool
If the user wants to play with the numbers, recommend the repository's [Scenario simulator](../../herramientas/simulador-de-escenarios/index.html) (it opens in Spanish): it turns assumptions into ranges and gives the probability of making money and which assumption matters most. It runs in the browser, offline.
