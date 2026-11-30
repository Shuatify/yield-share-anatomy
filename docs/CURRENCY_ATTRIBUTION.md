# Phase 2 — Currency, Hedging & Strategy Attribution

Scope: research repository only, frozen 2026-11-20 snapshot; website unchanged.

## Reproduction

From repository root, after adding these new files:

```bash
uv run --locked python -m yield_share_anatomy.currency_attribution
uv run --locked python -m yield_share_anatomy.cdr_monthly_probe
uv run --locked pytest -q
```

`currency_attribution` is intentionally independent of the Phase 1 pandas implementation as an audit cross-check. It uses only the Python standard library, computes NAV DRIP on its native calendar, uses backward BoC FX matching with maximum age 5 calendar days, and then selects common observations with exact pinned endpoints. Full, annual, complete-month and rolling 12-month returns are calculated from those observations. The first December is an anchor (not a monthly return); the final November is incomplete and excluded from monthly and rolling calculations. Annual results include explicitly dated partial 2022 and 2026 periods. Daily indices are normalized at the comparison start. Output files are under `outputs/currency_attribution/`; input files are never written.

The CDR probe is isolated from the main analysis: its input is month-labelled secondary-source prices, with the repository month-end dates as a separate column. It is **not** a verified daily CDR dataset and must not be used to publish a causal comparison. The CSV is a dated research evidence extract, not a substitute for vendor raw files. Its repository values are rounded to eight decimals in this extract; the primary analysis uses unrounded inputs.

## Roadmap and gates

- 2A: currency conversion, exact simple/log wealth identities, annual and rolling intervals. Independent calculations completed on pinned GitHub data; proposed Python module needs integrated execution with the full repo.
- 2B: CDR source audit. Month-level exploratory evidence obtained; daily data, split/ratio history and exact starting close not verified. Blocked from research-grade tracking attribution.
- 2C: construct a clearly labelled frictionless USD-return reference and executable-style forward-hedged counterfactual, with documented rebalancing, interest-rate carry, day count, transaction spread and timestamps. Use official ratios and forward rates if obtainable; do not fit the model to match CDR.
- 2D: recompute annual, monthly, rolling return, drawdown and effective beta against verified hedged benchmarks; compare aligned total-return indices and retain provisional cash-event limitation.
- 2E: examine YTSL financial statements and holdings, including derivative P&L, financing, fees and foreign-exchange contracts. Separate observable accounting items from unidentifiable causal counterfactuals.
- 2F: sensitivity to endpoints, hedging assumptions and market regimes; account for overlap of rolling windows.

Do not change the existing website until the revised interpretation has passed validation.
