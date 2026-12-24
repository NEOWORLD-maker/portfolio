# 🧩 Claude Skills in English

Ten business skills for Claude, translated from the [Spanish collection of 38](../skills/README.md). Each one is a `SKILL.md` file that gives Claude a fixed method, an output format and checks to run before it answers.

## The skills

| Score | Skill | What you get | Spanish original |
|:-:|---|---|---|
| **9** | [`cash-flow-forecast`](cash-flow-forecast/SKILL.md) | A 13-week cash forecast with its lowest point and the levers to fix a gap, cheapest first. | [`prevision-de-tesoreria`](../skills/finanzas/prevision-de-tesoreria/SKILL.md) |
| **9** | [`pricing-and-margins`](pricing-and-margins/SKILL.md) | Full cost, price waterfall and how much volume you can afford to lose after a price rise. | [`precios-y-margenes`](../skills/finanzas/precios-y-margenes/SKILL.md) |
| **9** | [`business-viability-analyst`](business-viability-analyst/SKILL.md) | A go / no-go verdict with market, unit economics, risks and a 90-day plan. The legal section covers Spain and the EU. | [`analista-viabilidad-comercializacion`](../skills/direccion/analista-viabilidad-comercializacion/SKILL.md) |
| **8** | [`decision-memo`](decision-memo/SKILL.md) | A 1-2 page document that management can approve or reject in one read. | [`memo-de-decision`](../skills/direccion/memo-de-decision/SKILL.md) |
| **8** | [`calibrated-forecast`](calibrated-forecast/SKILL.md) | An estimate with a base rate, a range and the signal that would prove it wrong. | [`pronostico-calibrado`](../skills/direccion/pronostico-calibrado/SKILL.md) |
| **8** | [`negotiation-leverage`](negotiation-leverage/SKILL.md) | Who holds the leverage in a deal, the move to make and the message to send. | [`lectura-de-poder`](../skills/comercial/lectura-de-poder/SKILL.md) |
| **8** | [`commercial-proposal`](commercial-proposal/SKILL.md) | A client proposal with three pricing options and answers to likely objections. | [`propuesta-comercial`](../skills/comercial/propuesta-comercial/SKILL.md) |
| **8** | [`positioning`](positioning/SKILL.md) | A positioning statement built from the customer's real alternative, plus key messages. | [`posicionamiento`](../skills/marketing/posicionamiento/SKILL.md) |
| **8** | [`conversion-optimization`](conversion-optimization/SKILL.md) | A 7-layer page audit, prioritized fixes and A/B tests with sample sizes. | [`optimizacion-de-conversion`](../skills/marketing/optimizacion-de-conversion/SKILL.md) |
| **8** | [`project-pre-mortem`](project-pre-mortem/SKILL.md) | The five likeliest ways a project fails, with early warning signs and thresholds. | [`pre-mortem`](../skills/pensamiento-y-decision/pre-mortem/SKILL.md) |

**About the scores.** They are the author's own usefulness ratings for the Spanish originals, from 1 to 10. They are not benchmark results. The Spanish originals of four of these skills have been [measured](../skills/evaluacion-resultados.md): only `business-viability-analyst` met a minimum criterion that Claude missed without the skill, and answers with a skill took longer. The English versions have not been measured. Three skills score 9. Thirteen score 8, and these seven were chosen among them to cover finance, strategy, sales, marketing and risk.

## Try one

Install a skill, then ask in plain language. All figures here are fictional.

| Ask Claude | Skill it should use |
|---|---|
| "We have €28,000 in the bank and payroll in two weeks. Will we make it to March?" | `cash-flow-forecast` |
| "A client wants 15% off or they'll go elsewhere. How do I answer?" | `negotiation-leverage` |
| "We open a second store in May. What could go wrong?" | `project-pre-mortem` |

## Install

- **Claude Code**: copy the skill's folder (the one containing `SKILL.md`) into `~/.claude/skills/`, or into `.claude/skills/` in your project.
- **Claude.ai**: zip the skill's folder and upload it in the Skills section of your settings.

## Good to know

- Five skills recommend a [browser calculator](../herramientas/) from this repository. The calculators work offline, and the links in the skills open them in English. The skills work without them.
- `business-viability-analyst` contains Spanish and EU rules, amounts and benchmarks dated up to December 2026. It tells Claude to check them in official sources before using them. It is not legal or tax advice.
- References to skills that exist only in Spanish were removed or replaced, so this set works on its own. If a translation and its original differ, the Spanish version is the reference.

## Author and license

Skills by [NEOWORLD-maker](https://github.com/NEOWORLD-maker), under the [MIT license](../skills/LICENSE).
