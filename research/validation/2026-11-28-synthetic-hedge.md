# Synthetic hedge scenarios — 2026-11-28

## Scope and provenance

This is a counterfactual experiment, not realized hedge attribution. Source repo pinned to https://github.com/Shuatify/yield-share-anatomy/tree/abeb202d1274c3ea79f35d530dcc7b61f14e63ef . TSLA and FX Git blob IDs: `19de8e23253654880dec7f76e5fd7ade53d2135b`, `62ee28b45a1ad74a771769e4c15dac4e9e339b89`. Full inputs retrieved via GitHub connector and calculations independently executed in JavaScript. The Python module implements the same equations; three synthetic tests passed, but the full repo integration suite and Python real-input run were not performed in this environment. Existing YTSL NAV result is independently reproduced in the preceding audit, with provisional cash events. No remote write or website change.

## Model

For beginning USD equity notional, selling USD forward gives wealth factor `G = U * X + F - X`, with U the USD stock gross return, X the spot USD/CAD gross change, F the contracted forward / beginning spot. The zero-carry case F=1 yields `1 + r_stock + r_stock*r_fx`. Daily means actual US stock sessions, including those not in NAV calendar; 983 prices, 982 intervals, max BoC as-of FX age 4 days. Monthly reset is at each last US trading session, with partial first and last months. Calendar-year anchors are last US sessions. FX is a reference rate, not synchronized executable closing FX.

Policy-rate proxy `F=(1+r_CA*dt)/(1+r_US*dt)` with prior-observation rates and ACT/365.25. The scenario spread multiplies F by `exp(-spread*dt)`. Rates are transcribed from public policy target histories (US midpoint, Canada overnight target), not short-tenor market yields or actual forward quotes. Effective dates used for CA are next day after decision, in line with the BoC implementation table; earlier dates not independently verified individually. Rates held fixed within each stock-session interval. Spread 30 or 60 bp is a sensitivity assumption, not an estimate of realized CDR costs. Source references:

- https://www.federalreserve.gov/fomc/fundsrate.htm
- https://tools.tnaado.ca/us/fomc-meeting-dates-fed-funds-history/ (effective dates and range cross-check)
- https://www.federalreserve.gov/newsevents/pressreleases/monetary20260916a1.htm
- https://www.bankofcanada.ca/core-functions/monetary-policy/key-interest-rate/
- https://www.bankofcanada.ca/stats/bank_rate
- https://www.bondstats.org/central-banks/policy-rate-history/bank-of-canada/ (earlier announcement-date archive)
- https://cdr.cibc.com/en/faq (daily ratio adjustment and forward spread; up to 0.60% on average annually)

## Results (2022-12-21 to 2026-11-20)

| Model | Cumulative return (%) |
|---|---:|
| TSLA CAD | 164.5446880330 |
| TSLA USD | 151.3774724960 |
| Zero carry, daily reset | 147.2070468288 |
| Zero carry, monthly reset | 146.7673088158 |
| Daily policy-rate proxy, no spread | 138.0967356050 |
| Daily proxy + 30 bp spread | 135.3199047082 |
| Daily proxy + 60 bp spread | 132.5754589414 |
| CDR (user-reported, not independently validated) | 129.92 |
| YTSL NAV DRIP (existing reconstructed result) | 120.4113949222 |

Policy differential integral: -0.0376112251882 over 3.9151266256 years (approximately -0.96 percentage points per year). The scenario bridge from USD to zero carry to policy proxy to 60 bp spread to reported CDR is 4.1704, 9.1103, 5.5213, 2.6555 pp respectively. These are differences between nested model scenarios and a provisional observation, NOT causal estimates of actual CDR components. A close terminal fit does not establish methodology or daily tracking. The 60 bp scenario is 12.1641 pp above YTSL, about 5.23% of model terminal wealth. This gap cannot isolate option or leverage contribution.

## CDR data status

CIBC directory https://cdr.cibc.com/en/cdr-directory/ exposes current ratio/forward values and interactive history controls; historical tables were not accessible through the available web retrieval. Do not use present ratio as historical. Two sources confirm 2026-11-20 close of 29.89: https://twelvedata.com/markets/978821/stock/tsx/tsla/historical-data and https://www.eoddata.com/stockquote/TSX/TSLA.htm . Exact starting price and daily historical ratio/forward rates remain unverified. Need dated exports covering both exchanges and corporate actions, preferably exact daily quote times. Do not substitute inferred ratio from market price as an official ratio.

## Reproduction

Copy the files into the repo without overwriting historical inputs. Run `uv run --locked python -m yield_share_anatomy.synthetic_hedge` and `uv run --locked pytest -q`. Compare summary with this report and retain generated outputs outside tracked snapshots. This is an incremental review package; the previous Phase 2A package remains separate.
