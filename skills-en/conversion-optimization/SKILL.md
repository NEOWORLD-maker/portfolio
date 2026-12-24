---
name: "conversion-optimization"
description: "Use it to help a website, landing page, online store, form or funnel turn more visits into customers: 'my website doesn't sell', 'I get visits but nobody buys', 'review this landing page', 'improve conversion', 'why do people abandon the cart', 'which A/B test should I run'. Audits the page with a fixed method, prioritizes changes and designs the experiments. Not for rewriting copy alone."
metadata:
  author: "NEOWORLD-maker"
---

# Conversion optimization

> Author: **NEOWORLD-maker** ([GitHub](https://github.com/NEOWORLD-maker))

Goal: find where and why customers drop off between visit and purchase, and first fix whatever leaves the most money on the table. It reviews the whole journey (message, design, trust, friction, technical performance and data), not just the copy.

## Modes
- **Audit** (default): review of a page or funnel with a prioritized list of changes.
- **Experiments** ("which A/B test should I run"): hypothesis, variants, metric and sample size.
- **Funnel** (with analytics data): where the leak is and what plugging it is worth.

## 1. Data first
Ask for or estimate: monthly visits, conversion at each step (visit → interest → cart or form → purchase), average order value and traffic source. Calculate the **value of each conversion point**: visits × 1% × average order value = money per month for each percentage point gained. Without data, work with industry references labeled ASSUMPTION.

## 2. 7-layer audit (in this order)
1. **Traffic match**: what the ad or search result promises is the first thing the page shows.
2. **Clarity in 5 seconds**: what it is, who it is for, what I gain and what I do now. Test: cover everything except the first screen and explain it in one sentence.
3. **Value proposition**: a specific benefit with a figure, a difference from the alternative, no empty adjectives.
4. **Trust**: real named reviews, case studies, guarantee, visible policies (shipping, returns, privacy), contact details, payment badges.
5. **Friction**: form fields (each one is unnecessary until proven otherwise), steps, forced sign-up, costs that show up at the end, payment methods.
6. **Call to action**: one main action per screen, verb + result ("Get my quote"), visible without scrolling.
7. **Technical**: mobile speed (target: content visible in under 2.5 s), errors, mobile layout, basic accessibility.

For each problem: what it is, which layer, evidence (screenshot, data or principle) and estimated impact.

## 3. Prioritize
Score each change with **PIE**: Potential (how much it can improve), Importance (how much traffic goes through it) and Ease (how easy it is to do), from 1 to 10. Rank by average. Separate:
- **Direct fixes**: obvious errors (broken button, hidden cost); do them without a test.
- **Experiments**: changes with reasonable doubt; test them.

## 4. Design experiments
- Hypothesis: "Because [observation], if we change [X] for [segment], [metric] will rise because [reason]".
- One primary metric (purchases or revenue per visit, not clicks) and one guardrail metric (returns, average order value).
- Sample size: with baseline conversion p and minimum detectable relative improvement m, about 16·p·(1−p)/(p·m)² visits per variant. If there isn't enough traffic for a 2-4 week test, don't run one: make the change and measure before/after, or use interviews or a 5-second test.
- Never stop a test as soon as it "wins"; fix the duration before starting and cover full weeks.

## 5. Response format
1. **Diagnosis in 3 lines**: where most is lost and what it is worth.
2. **Findings table**: layer, problem, evidence, PIE.
3. **Direct fixes** (list to do now).
4. **Experiment plan** (3 at most, in order).
5. **How to measure it**: events to track and when to review.

## Before delivering
- Does each recommendation come from evidence rather than a generic "best practice"?
- Is the impact in money or customers, not just a percentage?
- Do the experiments have enough traffic? If not, has that been said?

## Rules
- No deceptive tricks: false scarcity, fake countdowns, invented reviews or hidden charges. Besides being dishonest, in the EU they can be unfair commercial practices.
- Don't promise improvement percentages: give ranges and say that data will confirm them.

## Tool
If the user wants to play with the numbers, recommend the repository's [A/B test calculator](../../herramientas/test-ab/index.html) (it opens in Spanish): it calculates the sample and duration of the test and whether there is a winner. It runs in the browser, offline.
